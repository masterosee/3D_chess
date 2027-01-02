import re

import chess
from channels.generic.websocket import AsyncJsonWebsocketConsumer

ACCESS = {}   # navigation libre des eleves, par salle (faux = verrouille)
BOARDS = {}      # partie en direct, par salle
WORKSHOPS = {}   # atelier (placement libre des pièces), par salle
NAVS = {}        # dernier onglet ouvert par le prof, par salle (« Suivre le prof »)

from channels.db import database_sync_to_async


PRESENCE = {}   # salle -> {"teacher": connexions du prof, "students": {nom: connexions}}


@database_sync_to_async
def room_allowed(user, room):
    from .access import classroom_ok
    return classroom_ok(user, room)


def _log_presence(room, user, joined):
    """Journal du suivi des profs : ouvre et ferme les seances, note le nombre d'eleves."""
    try:
        from django.utils import timezone
        from .models import Classroom, ClassSession
        c = Classroom.objects.filter(code=room).first()
        if c is None:
            return
        now = timezone.now()
        p = PRESENCE.setdefault(room, {"teacher": 0, "students": {}})
        is_teacher = user.is_staff and (c.teacher_id == user.id or (c.teacher_id is None and not user.is_superuser))
        if is_teacher:
            p["teacher"] = max(0, p["teacher"] + (1 if joined else -1))
        elif not user.is_staff:
            n = p["students"].get(user.username, 0) + (1 if joined else -1)
            if n > 0:
                p["students"][user.username] = n
            else:
                p["students"].pop(user.username, None)
        else:
            return   # superuser ou autre prof de passage : on ne compte pas
        s = ClassSession.objects.filter(classroom=c, ended_at__isnull=True).order_by("-started_at").first()
        if is_teacher and joined and p["teacher"] == 1 and s is not None:
            s.ended_at = s.last_seen   # seance restee ouverte (redemarrage du serveur)
            s.save(update_fields=["ended_at"])
            s = None
        if p["teacher"] > 0:
            if s is None:
                s = ClassSession(classroom=c, code=c.code, started_at=now,
                                 teacher=(c.teacher if c.teacher_id else (user if is_teacher else None)))
            s.max_students = max(s.max_students, len(p["students"]))
            s.last_seen = now
            s.save()
        elif s is not None:
            s.ended_at = now
            s.last_seen = now
            s.save(update_fields=["ended_at", "last_seen"])
    except Exception as e:   # le journal ne doit jamais empecher un cours
        print("journal des cours :", e)


log_presence = database_sync_to_async(_log_presence)


SQUARE = re.compile(r"^[a-h][1-8]$")
PIECE_CHARS = set("KQRBNPkqrbnp")
MARK_CHARS = {"y", "r", "g"}
EVENT_ACTIONS = {"place", "move", "erase", "mark", "clear", "reset", "load", "undo"}
NAV_MODES = {"play", "workshop", "board", "pieces", "moves", "mate", "tactics", "strategy", "notation"}


def snapshot(board):
    """Position + état de la partie (échec, mat, pat, nulle) + dernier coup."""
    if board.is_checkmate():
        status = "checkmate"
    elif board.is_stalemate():
        status = "stalemate"
    elif (board.is_insufficient_material() or board.is_seventyfive_moves()
          or board.is_fivefold_repetition()):
        status = "draw"
    elif board.is_check():
        status = "check"
    else:
        status = "playing"
    last = board.peek().uci() if board.move_stack else None
    return {"type": "state", "fen": board.fen(), "status": status, "last": last}


def clean_workshop(content):
    """Ne garde que des cases, pièces et repères valides (jamais confiance au navigateur)."""
    pieces, marks = {}, {}
    raw = content.get("pieces")
    if isinstance(raw, dict):
        for sq, p in raw.items():
            if (isinstance(sq, str) and SQUARE.match(sq)
                    and isinstance(p, str) and len(p) == 1 and p in PIECE_CHARS):
                pieces[sq] = p
    raw = content.get("marks")
    if isinstance(raw, dict):
        for sq, c in raw.items():
            if isinstance(sq, str) and SQUARE.match(sq) and isinstance(c, str) and c in MARK_CHARS:
                marks[sq] = c
    event = None
    ev = content.get("event")
    if isinstance(ev, dict) and ev.get("a") in EVENT_ACTIONS:
        event = {"a": ev["a"]}
        p = ev.get("p")
        if isinstance(p, str) and len(p) == 1 and p in PIECE_CHARS:
            event["p"] = p
        for key in ("from", "to"):
            v = ev.get(key)
            if isinstance(v, str) and SQUARE.match(v):
                event[key] = v
        if isinstance(ev.get("on"), bool):
            event["on"] = ev["on"]
    return {"type": "wb", "pieces": pieces, "marks": marks, "event": event}


PIECE_KEYS = {"all", "king", "queen", "rook", "bishop", "knight", "pawn"}
COLORS = {"white", "black"}

def clean_nav(content):
    """Onglet, leçon/étape, pièce, couleur et case que le prof présente ; tout le reste est ignoré."""
    mode = content.get("mode")
    if not isinstance(mode, str) or mode not in NAV_MODES:
        return None
    nav = {"type": "nav", "mode": mode}
    for key in ("lesson", "step"):
        v = content.get(key)
        if isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 99:
            nav[key] = v
    for key in ("piece", "color"):
        v = content.get(key)
        if isinstance(v, str) and len(v) <= 20:
            nav[key] = v
    for key in ("f", "r"):
        v = content.get(key)
        if isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 7:
            nav[key] = v
    line = content.get("line")
    if isinstance(line, str) and line in ("none", "file", "rank", "diag"):
        nav["line"] = line
    if isinstance(content.get("start"), bool):
        nav["start"] = content["start"]
    return nav


def workshop_snapshot(room):
    state = WORKSHOPS.get(room, {"pieces": {}, "marks": {}})
    return {"type": "wb", "pieces": state["pieces"], "marks": state["marks"], "event": None}


class BoardConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        user = self.scope["user"]
        if not user.is_authenticated:
            await self.close()
            return
        if not await room_allowed(user, self.scope["url_route"]["kwargs"]["room"]):
            await self.close()
            return
        self.is_teacher = user.is_staff
        self.room = self.scope["url_route"]["kwargs"]["room"]
        self.group = f"board_{self.room}"
        self.board = BOARDS.setdefault(self.room, chess.Board())
        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.accept()
        await log_presence(self.room, user, True)
        self._logged = True
        await self.send_json(snapshot(self.board))
        await self.send_json(workshop_snapshot(self.room))
        await self.send_json(ACCESS.get(self.room, {"type": "access", "free": False}))
        if self.room in NAVS:
            await self.send_json(NAVS[self.room])

    async def disconnect(self, code):
        if getattr(self, "_logged", False):
            await log_presence(self.room, self.scope["user"], False)
        if hasattr(self, "group"):
            await self.channel_layer.group_discard(self.group, self.channel_name)

    async def receive_json(self, content):
        if not self.is_teacher:
            await self.send_json({"type": "error", "code": "teacher_only", "message": "Seul le prof peut jouer"})
            return
        kind = content.get("type")

        if kind == "access":                  # le prof autorise (ou non) la navigation libre des eleves
            payload = {"type": "access", "free": bool(content.get("free"))}
            ACCESS[self.room] = payload
            await self.channel_layer.group_send(self.group, {"type": "broadcast", "payload": payload})
            return
        if kind == "nav":                     # le prof change d'onglet : les élèves qui le suivent le suivent
            nav = clean_nav(content)
            if nav:
                NAVS[self.room] = nav
                await self.channel_layer.group_send(self.group, {"type": "broadcast", "payload": nav})
            return

        if kind == "wb":                      # atelier : placement libre
            data = clean_workshop(content)
            WORKSHOPS[self.room] = {"pieces": data["pieces"], "marks": data["marks"]}
            await self.channel_layer.group_send(self.group, {"type": "broadcast", "payload": data})
            return

        if kind == "move":
            try:
                self.board.push(self.board.parse_uci(content["uci"]))
            except (ValueError, KeyError, TypeError):
                await self.send_json({"type": "error", "code": "illegal", "message": "Coup illégal"})
                return
        elif kind == "reset":
            self.board.reset()
            if content.get("first") == "black":      # variante : les noirs jouent en premier
                self.board.turn = chess.BLACK
        elif kind == "undo" and self.board.move_stack:
            self.board.pop()
        else:
            return
        await self.channel_layer.group_send(
            self.group,
            {"type": "broadcast", "payload": snapshot(self.board)},
        )

    async def broadcast(self, event):
        await self.send_json(event["payload"])
        