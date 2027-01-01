// Le menu Parametres de Vermisel 3D : volume du jeu, plein ecran ou fenetre.  Compile avec IntroVermisel.cs (voir regler_moteur.py), cree par IntroVermisel et garde pendant tout le jeu.
// Il s'affiche sur le tableau noir de la scene "parametres" (images parametres.jpg, menu.jpg : voir construire.py) et, pendant la partie, dans un panneau ouvert par l'engrenage en haut a droite.
using System; using System.Collections.Generic; using System.Reflection;
using UnityEngine; using UnityEngine.EventSystems; using UnityEngine.UI; using UnityEngine.Video;
public class Parametres : MonoBehaviour {
    const float FORMAT = 16f / 9; const string VOLUME = "vermisel_volume", LARGEUR = "vermisel_largeur", HAUTEUR = "vermisel_hauteur";
    static readonly Color CRAIE = new Color(.93f, .93f, .89f), JAUNE = new Color(.98f, .87f, .47f), TABLEAU = new Color(.10f, .19f, .16f), BOIS = new Color(.42f, .29f, .17f), BLEU = new Color(0, .47f, .78f);
    static Parametres moi; static int volume = 100;
    public static float Gain { get { return volume * volume / 10000f; } }   // au carre : l'oreille entend alors des pas reguliers
    public static void Creer() { if (moi != null) return; var g = new GameObject("Parametres"); DontDestroyOnLoad(g); moi = g.AddComponent<Parametres>(); }

    RectTransform page, coin, reglages; GameObject panneau; CanvasGroup groupe; Font police; readonly Image[] barres = new Image[10]; Text pourcent, plein, fenetre; Image traitPlein, traitFenetre, engrenage;
    bool ouvert, journal; string image = ""; float prochain, stable; int l, h; bool? etat; Main principal; EcranIntro intro;
    readonly Dictionary<Camera, float> tailles = new Dictionary<Camera, float>();

    void Awake() {
        journal = Array.IndexOf(Environment.GetCommandLineArgs(), "-journal-intro") >= 0;
        volume = Mathf.Clamp(PlayerPrefs.GetInt(VOLUME, 100), 0, 100); AudioListener.volume = Gain; police = Font.CreateDynamicFontFromOSFont(new[] { "Segoe Print", "Comic Sans MS", "Arial" }, 60);
        var c = gameObject.AddComponent<Canvas>(); c.renderMode = RenderMode.ScreenSpaceOverlay; c.sortingOrder = 20000; gameObject.AddComponent<GraphicRaycaster>();
        // la page fait toujours 1920 x 1080 et recouvre exactement l'image du jeu
        var voile = Boite("voile", transform, 0, 0, 0, 0); voile.anchorMin = Vector2.zero; voile.anchorMax = Vector2.one; voile.gameObject.AddComponent<Image>().color = new Color(0, 0, 0, .6f); panneau = voile.gameObject;   // bloque aussi les clics du jeu
        page = Boite("page", transform, 0, 0, 1920, 1080); var cadre = Boite("cadre", page, 0, 0, 1240, 700); cadre.gameObject.AddComponent<Image>().color = BOIS; cadre.SetParent(voile, false);
        Boite("fond", cadre, 0, 0, 1204, 664).gameObject.AddComponent<Image>().color = TABLEAU; Mot("Paramètres", cadre, 0, 250, 800, 84, JAUNE); Bouton("Fermer", cadre, 0, -262, 300, 54, CRAIE, () => Ouvrir(false));
        reglages = Boite("reglages", page, 0, 0, 1100, 360); groupe = reglages.gameObject.AddComponent<CanvasGroup>();
        Mot("Volume", reglages, -390, 90, 320, 60, CRAIE); Bouton("-", reglages, -180, 90, 90, 84, CRAIE, () => Regler(volume - 10)); Bouton("+", reglages, 290, 90, 90, 84, CRAIE, () => Regler(volume + 10)); pourcent = Mot("", reglages, 440, 90, 200, 54, JAUNE);
        var zone = Boite("barres", reglages, 55, 90, 360, 110); zone.gameObject.AddComponent<Image>().color = Color.clear; zone.gameObject.AddComponent<Glissiere>().change = x => Regler(Mathf.CeilToInt(x * 10 - .15f) * 10);
        for (int i = 0; i < 10; i++) { var b = Boite("barre", zone, -162 + 36 * i, -45 + (26 + 7 * i) / 2f, 22, 26 + 7 * i); barres[i] = b.gameObject.AddComponent<Image>(); barres[i].raycastTarget = false; }
        Mot("Affichage", reglages, -390, -80, 320, 60, CRAIE); plein = Bouton("Plein écran", reglages, 0, -80, 380, 56, CRAIE, () => Ecran(true)); fenetre = Bouton("Fenêtre", reglages, 360, -80, 300, 56, CRAIE, () => Ecran(false));
        traitPlein = Boite("trait", reglages, 0, -128, 320, 6).gameObject.AddComponent<Image>(); traitFenetre = Boite("trait", reglages, 360, -128, 220, 6).gameObject.AddComponent<Image>(); traitPlein.color = traitFenetre.color = JAUNE;
        coin = Boite("coin", transform, 0, 0, 0, 0); coin.anchorMin = coin.anchorMax = coin.pivot = Vector2.one; var e = Boite("engrenage", coin, -72, -72, 76, 76); engrenage = e.gameObject.AddComponent<Image>(); engrenage.sprite = Engrenage(); engrenage.color = BLEU; Cliquable(e, () => Ouvrir(!ouvert));
        Ouvrir(false); groupe.alpha = 0; Montrer();
    }
    static RectTransform Boite(string n, Transform p, float x, float y, float w, float h) { var r = new GameObject(n, typeof(RectTransform)).GetComponent<RectTransform>(); r.SetParent(p, false); r.anchoredPosition = new Vector2(x, y); r.sizeDelta = new Vector2(w, h); return r; }
    Text Mot(string texte, Transform p, float x, float y, float w, int taille, Color c) {
        var t = Boite(texte, p, x, y, w, 110).gameObject.AddComponent<Text>(); t.font = police; t.fontSize = taille; t.text = texte; t.color = c; t.alignment = TextAnchor.MiddleCenter; t.horizontalOverflow = HorizontalWrapMode.Overflow; t.verticalOverflow = VerticalWrapMode.Overflow; t.raycastTarget = false; return t;
    }
    static void Cliquable(RectTransform r, Action a) { var b = r.gameObject.AddComponent<Button>(); b.transition = Selectable.Transition.None; var n = b.navigation; n.mode = Navigation.Mode.None; b.navigation = n; b.onClick.AddListener(() => a()); r.gameObject.AddComponent<Survol>(); }
    Text Bouton(string texte, Transform p, float x, float y, float w, int taille, Color c, Action a) { var t = Mot(texte, p, x, y, w, taille, c); t.raycastTarget = true; Cliquable(t.rectTransform, a); return t; }
    static Sprite Engrenage() {
        const int N = 128; var t = new Texture2D(N, N, TextureFormat.RGBA32, true); var px = new Color32[N * N];
        for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) {
            float a = x - 63.5f, b = y - 63.5f, r = Mathf.Sqrt(a * a + b * b), dent = Mathf.Clamp01(.5f + 5 * Mathf.Cos(8 * Mathf.Atan2(b, a))), bord = Mathf.Lerp(44, 60, dent);
            px[y * N + x] = new Color(1, 1, 1, Mathf.Clamp01(bord - r) * Mathf.Clamp01(r - 20));
        }
        t.SetPixels32(px); t.Apply(true); return Sprite.Create(t, new Rect(0, 0, N, N), Vector2.one / 2);
    }

    void Ouvrir(bool o) { ouvert = o; panneau.SetActive(o); if (journal) Debug.Log("PARAM panneau " + o); }
    void Regler(int v) { v = Mathf.Clamp(v, 0, 100); if (v == volume) return; volume = v; AudioListener.volume = Gain; PlayerPrefs.SetInt(VOLUME, v); PlayerPrefs.Save(); Montrer(); Videos(); if (journal) Debug.Log("PARAM volume " + v); }
    void Ecran(bool p) {
        int sl = Display.main.systemWidth, sh = Display.main.systemHeight;
        if (p) Screen.SetResolution(sl, sh, FullScreenMode.FullScreenWindow);
        else { int y = PlayerPrefs.GetInt(HAUTEUR, sh * 3 / 4), x = PlayerPrefs.GetInt(LARGEUR, 0); if (x == 0) { x = Mathf.Min((int)(y * FORMAT), sl * 9 / 10); y = (int)(x / FORMAT); } Screen.SetResolution(Mathf.Min(x, sl), Mathf.Min(y, sh), FullScreenMode.Windowed); }
        if (journal) Debug.Log("PARAM ecran " + (p ? "plein" : "fenetre"));
    }
    void Montrer() {
        for (int i = 0; i < 10; i++) barres[i].color = i * 10 < volume ? JAUNE : new Color(1, 1, 1, .16f); pourcent.text = volume + " %"; bool p = Screen.fullScreen; etat = p;
        plein.color = p ? JAUNE : CRAIE; fenetre.color = p ? CRAIE : JAUNE; traitPlein.enabled = p; traitFenetre.enabled = !p;
    }
    // le son des videos ne passe pas par AudioListener
    void Videos() { foreach (var v in FindObjectsOfType<VideoPlayer>()) if (v.GetComponent<EcranIntro>() == null) for (ushort i = 0; i < v.audioTrackCount; i++) v.SetDirectAudioVolume(i, Gain); }
    string Image() {
        if (principal == null) principal = FindObjectOfType<Main>(); if (principal == null) return "";
        var f = typeof(Main).GetField("m_SEGMentEngine", BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public); var m = f.GetValue(principal) as SEGMent.Engine; if (m == null) return "";
        try { return System.IO.Path.GetFileNameWithoutExtension(m.GetCurrentRoomBackgroundImageURL() ?? ""); } catch (Exception) { return ""; }   // partie pas encore chargee
    }
    void Update() {
        if (Input.GetKeyDown(KeyCode.F11)) Ecran(!Screen.fullScreen);
        if (Time.unscaledTime > prochain) { prochain = Time.unscaledTime + .1f; var i = Image(); if (i != image) { image = i; if (journal) Debug.Log("PARAM image " + i); } intro = FindObjectOfType<EcranIntro>(); Videos(); }
        bool tableau = image == "parametres", visible = image != "" && intro == null;
        if (ouvert && (tableau || !visible)) Ouvrir(false);
        coin.gameObject.SetActive(visible && !tableau && image != "menu");
        bool montre = ouvert || tableau && visible; groupe.alpha = ouvert ? 1 : Mathf.MoveTowards(groupe.alpha, montre ? 1 : 0, Time.unscaledDeltaTime * (montre ? 2.5f : 8)); groupe.blocksRaycasts = montre;
        float k = Mathf.Min(Screen.width / 1920f, Screen.height / 1080f); page.localScale = coin.localScale = panneau.transform.GetChild(0).localScale = Vector3.one * k; reglages.anchoredPosition = new Vector2(0, tableau ? 40 : 0);
        if (etat != Screen.fullScreen) Montrer();
        // retient la taille choisie en tirant sur les bords (mais pas celle d'une fenetre agrandie au maximum)
        if (l != Screen.width || h != Screen.height) { l = Screen.width; h = Screen.height; stable = Time.unscaledTime + 1; if (journal) Debug.Log("PARAM taille " + l + "x" + h); }
        else if (stable > 0 && Time.unscaledTime > stable) { stable = 0; if (!Screen.fullScreen && l < Display.main.systemWidth * .97f && h > 200) { PlayerPrefs.SetInt(LARGEUR, l); PlayerPrefs.SetInt(HAUTEUR, h); PlayerPrefs.Save(); } }
    }
    void LateUpdate() {
        // Echap ferme le panneau au lieu de proposer de quitter
        if (ouvert && Input.GetKeyDown(KeyCode.Escape)) { Ouvrir(false); var ui = FindObjectOfType<UIManager>(); var f = typeof(UIManager).GetField("m_exitPanel", BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public); var q = ui != null ? f.GetValue(ui) as GameObject : null; if (q != null) q.SetActive(false); }
        // fenetre plus etroite que 16/9 : la camera recule pour que l'image tienne en entier
        var c = Camera.main; if (c == null || !c.orthographic) return; float a = (float)Screen.width / Screen.height; bool etroit = a < FORMAT - .005f;
        if (etroit) { if (!tailles.ContainsKey(c)) tailles[c] = c.orthographicSize; c.orthographicSize = tailles[c] * FORMAT / a; } else if (tailles.ContainsKey(c)) { c.orthographicSize = tailles[c]; tailles.Remove(c); }
    }
}
public class Survol : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler {
    public void OnPointerEnter(PointerEventData e) { transform.localScale = Vector3.one * 1.1f; }
    public void OnPointerExit(PointerEventData e) { transform.localScale = Vector3.one; }
    void OnDisable() { transform.localScale = Vector3.one; }
}
public class Glissiere : MonoBehaviour, IPointerDownHandler, IDragHandler {
    public Action<float> change;
    void Lire(PointerEventData e) { Vector2 p; var r = (RectTransform)transform; if (RectTransformUtility.ScreenPointToLocalPointInRectangle(r, e.position, e.pressEventCamera, out p)) change(Mathf.Clamp01(p.x / r.rect.width + .5f)); }
    public void OnPointerDown(PointerEventData e) { Lire(e); }
    public void OnDrag(PointerEventData e) { Lire(e); }
}
