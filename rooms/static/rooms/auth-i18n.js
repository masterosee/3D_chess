/* Traductions des pages Connexion et Inscription (FR / EN / ES).
   Même clé de mémoire que le tableau de bord : "chess_lang". */
(function () {
  "use strict";

  var T = {
    fr: {
      title_login: "Connexion · Échecs en 3D",
      title_signup: "Inscription · Échecs en 3D",
      lang_group: "Langue",
      login_h1: "Apprendre les échecs en 3D",
      login_sub: "Connecte-toi pour rejoindre ta classe",
      username: "Nom d'utilisateur",
      username_ph_login: "Ton nom d'utilisateur",
      password: "Mot de passe",
      password_ph_login: "Ton mot de passe",
      login_btn: "Se connecter",
      no_account: "Pas encore de compte ?",
      create_account: "Créer un compte",
      signup_h1: "Créer un compte",
      signup_sub: "Rejoins ta classe d'échecs en 3D",
      username_ph_new: "Choisis un nom d'utilisateur",
      username_help: "150 caractères maximum : lettres, chiffres et @ . + - _ seulement.",
      password_ph_new: "Choisis un mot de passe",
      pw_help: "<ul><li>Ton mot de passe ne peut pas être trop semblable à ton nom d'utilisateur.</li><li>Il doit contenir au moins 8 caractères.</li><li>Il ne peut pas être un mot de passe trop courant.</li><li>Il ne peut pas être entièrement numérique.</li></ul>",
      confirm: "Confirmer le mot de passe",
      confirm_ph: "Écris-le une deuxième fois",
      signup_btn: "S'inscrire",
      have_account: "Déjà un compte ?",
      login_link: "Se connecter",
      err_login: "Nom d'utilisateur ou mot de passe incorrect. Attention : les deux champs sont sensibles à la casse.",
      err_inactive: "Ce compte est désactivé.",
      err_required: "Ce champ est obligatoire.",
      err_exists: "Ce nom d'utilisateur existe déjà.",
      err_username_invalid: "Nom d'utilisateur invalide : lettres, chiffres et @ . + - _ seulement.",
      err_mismatch: "Les deux mots de passe ne correspondent pas.",
      err_short: "Ce mot de passe est trop court : il doit contenir au moins 8 caractères.",
      err_common: "Ce mot de passe est trop courant.",
      err_numeric: "Ce mot de passe est entièrement numérique.",
      err_similar: "Ce mot de passe est trop semblable à ton nom d'utilisateur."
    },
    en: {
      title_login: "Sign in · 3D Chess",
      title_signup: "Sign up · 3D Chess",
      lang_group: "Language",
      login_h1: "Learn chess in 3D",
      login_sub: "Sign in to join your class",
      username: "Username",
      username_ph_login: "Your username",
      password: "Password",
      password_ph_login: "Your password",
      login_btn: "Sign in",
      no_account: "No account yet?",
      create_account: "Create an account",
      signup_h1: "Create an account",
      signup_sub: "Join your 3D chess class",
      username_ph_new: "Choose a username",
      username_help: "150 characters or fewer. Letters, digits and @ . + - _ only.",
      password_ph_new: "Choose a password",
      pw_help: "<ul><li>Your password can't be too similar to your username.</li><li>It must contain at least 8 characters.</li><li>It can't be a commonly used password.</li><li>It can't be entirely numeric.</li></ul>",
      confirm: "Confirm password",
      confirm_ph: "Type it again",
      signup_btn: "Sign up",
      have_account: "Already have an account?",
      login_link: "Sign in",
      err_login: "Incorrect username or password. Note that both fields are case-sensitive.",
      err_inactive: "This account is inactive.",
      err_required: "This field is required.",
      err_exists: "This username is already taken.",
      err_username_invalid: "Invalid username: letters, digits and @ . + - _ only.",
      err_mismatch: "The two passwords don't match.",
      err_short: "This password is too short. It must contain at least 8 characters.",
      err_common: "This password is too common.",
      err_numeric: "This password is entirely numeric.",
      err_similar: "This password is too similar to your username."
    },
    es: {
      title_login: "Iniciar sesión · Ajedrez en 3D",
      title_signup: "Registro · Ajedrez en 3D",
      lang_group: "Idioma",
      login_h1: "Aprende ajedrez en 3D",
      login_sub: "Inicia sesión para unirte a tu clase",
      username: "Nombre de usuario",
      username_ph_login: "Tu nombre de usuario",
      password: "Contraseña",
      password_ph_login: "Tu contraseña",
      login_btn: "Iniciar sesión",
      no_account: "¿Aún no tienes cuenta?",
      create_account: "Crear una cuenta",
      signup_h1: "Crear una cuenta",
      signup_sub: "Únete a tu clase de ajedrez en 3D",
      username_ph_new: "Elige un nombre de usuario",
      username_help: "150 caracteres como máximo: solo letras, números y @ . + - _",
      password_ph_new: "Elige una contraseña",
      pw_help: "<ul><li>Tu contraseña no puede ser demasiado parecida a tu nombre de usuario.</li><li>Debe tener al menos 8 caracteres.</li><li>No puede ser una contraseña de uso común.</li><li>No puede ser solo numérica.</li></ul>",
      confirm: "Confirmar contraseña",
      confirm_ph: "Escríbela otra vez",
      signup_btn: "Registrarse",
      have_account: "¿Ya tienes cuenta?",
      login_link: "Iniciar sesión",
      err_login: "Nombre de usuario o contraseña incorrectos. Ojo: ambos campos distinguen mayúsculas y minúsculas.",
      err_inactive: "Esta cuenta está desactivada.",
      err_required: "Este campo es obligatorio.",
      err_exists: "Este nombre de usuario ya existe.",
      err_username_invalid: "Nombre de usuario no válido: solo letras, números y @ . + - _",
      err_mismatch: "Las dos contraseñas no coinciden.",
      err_short: "Esta contraseña es demasiado corta: debe tener al menos 8 caracteres.",
      err_common: "Esta contraseña es demasiado común.",
      err_numeric: "Esta contraseña es solo numérica.",
      err_similar: "Esta contraseña es demasiado parecida a tu nombre de usuario."
    }
  };

  /* Messages d'erreur de Django (en anglais ou en français) -> clé de traduction */
  var ERR_RULES = [
    [/correct username|nom d.utilisateur et un mot de passe valides/i, "err_login"],
    [/inactive|inactif|désactivé/i, "err_inactive"],
    [/already exists|existe déjà|already taken/i, "err_exists"],
    [/valid username|nom d.utilisateur valide/i, "err_username_invalid"],
    [/didn.t match|did not match|ne correspondent pas/i, "err_mismatch"],
    [/too short|trop court/i, "err_short"],
    [/too common|trop courant|trop commun/i, "err_common"],
    [/entirely numeric|enti[eè]rement num/i, "err_numeric"],
    [/too similar|trop semblable|trop proche/i, "err_similar"],
    [/required|obligatoire/i, "err_required"]
  ];

  var LANG = "fr";
  try {
    var saved = localStorage.getItem("chess_lang");
    if (saved && T[saved]) LANG = saved;
  } catch (e) {}

  function tr(k) { return (T[LANG] && T[LANG][k]) || T.fr[k] || ""; }
  function $all(sel) { return Array.prototype.slice.call(document.querySelectorAll(sel)); }

  function apply(l) {
    LANG = l;
    try { localStorage.setItem("chess_lang", l); } catch (e) {}
    document.documentElement.lang = l;

    var tk = document.body.getAttribute("data-title-key");
    if (tk) document.title = tr(tk);

    $all("[data-i18n]").forEach(function (el) { el.textContent = tr(el.getAttribute("data-i18n")); });
    $all("[data-i18n-html]").forEach(function (el) { el.innerHTML = tr(el.getAttribute("data-i18n-html")); });
    $all("[data-i18n-ph]").forEach(function (el) { el.setAttribute("placeholder", tr(el.getAttribute("data-i18n-ph"))); });
    $all("[data-i18n-aria]").forEach(function (el) { el.setAttribute("aria-label", tr(el.getAttribute("data-i18n-aria"))); });

    $all(".errors li").forEach(function (li) {
      if (!li.hasAttribute("data-orig")) li.setAttribute("data-orig", li.textContent);
      var orig = li.getAttribute("data-orig");
      var out = orig;
      for (var i = 0; i < ERR_RULES.length; i++) {
        if (ERR_RULES[i][0].test(orig)) { out = tr(ERR_RULES[i][1]); break; }
      }
      li.textContent = out;
    });

    $all(".flag").forEach(function (f) {
      f.setAttribute("aria-pressed", String(f.getAttribute("data-lang") === l));
    });
  }

  $all(".flag").forEach(function (f) {
    f.addEventListener("click", function () { apply(f.getAttribute("data-lang")); });
  });

  apply(LANG);
})();

