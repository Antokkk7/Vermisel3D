// L'introduction de Vermisel 3D : la video se joue pendant que le jeu charge derriere ; "PASSER" apparait quand il est pret.
// Remplace le script MainIntro du moteur SEGMent (voir regler_moteur.py). Les premiers champs sont ceux de MainIntro, dans le meme ordre : Unity les relit tels quels.
using System; using System.Collections; using System.Collections.Generic; using System.Reflection;
using UnityEngine; using UnityEngine.SceneManagement; using UnityEngine.UI; using UnityEngine.Video;
public class IntroVermisel : MonoBehaviour {
    public bool m_mustStreamVideo; public string m_sceneToGoToOnClick; public float m_fadeOutTime; public Image m_loadingAdviceImage; public VideoPlayer m_videoPlayer; public CanvasGroup m_canvasGroup;
    public Text m_skipText; public string m_standaloneText; public string m_androidText; public MakeTextTemporallyAppears m_textBlinking;
    void Start() {
        Parametres.Creer();
        if (m_videoPlayer != null) m_videoPlayer.gameObject.SetActive(false);
        if (m_skipText != null) m_skipText.enabled = false;
        var g = new GameObject("IntroVermisel"); DontDestroyOnLoad(g); g.AddComponent<EcranIntro>().Commencer(m_sceneToGoToOnClick, m_skipText != null ? m_skipText.font : null);
    }
}
public class EcranIntro : MonoBehaviour {
    const float FONDU = .8f, SON = .45f, ATTENTE_VIDEO = 8;
    string scene; bool finie, pret, sortie; float volume; RawImage ecran; CanvasGroup tout, bouton, attente; RectTransform zone, trait; VideoPlayer v; bool journal; float fige;
    readonly Dictionary<Camera, int> cameras = new Dictionary<Camera, int>();
    public void Commencer(string s, Font police) {
        scene = s; journal = Array.IndexOf(Environment.GetCommandLineArgs(), "-journal-intro") >= 0; volume = AudioListener.volume; AudioListener.volume = 0;
        var c = gameObject.AddComponent<Canvas>(); c.renderMode = RenderMode.ScreenSpaceOverlay; c.sortingOrder = 30000;
        var k = gameObject.AddComponent<CanvasScaler>(); k.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; k.referenceResolution = new Vector2(1920, 1080); k.matchWidthOrHeight = .5f;
        gameObject.AddComponent<GraphicRaycaster>(); tout = gameObject.AddComponent<CanvasGroup>();
        var noir = Boite("noir", transform, Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero).gameObject.AddComponent<Image>(); noir.color = Color.black;   // cache le jeu et bloque ses clics
        ecran = Boite("video", transform, Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero).gameObject.AddComponent<RawImage>(); ecran.color = Color.black; ecran.raycastTarget = false;
        var f = ecran.gameObject.AddComponent<AspectRatioFitter>(); f.aspectMode = AspectRatioFitter.AspectMode.FitInParent; f.aspectRatio = 16f / 9;
        var bas = new Vector2(1, 0); attente = Mot("CHARGEMENT", police, 24, .5f, out trait); bouton = Mot("PASSER  >", police, 34, 1, out zone); bouton.alpha = 0;
        StartCoroutine(Jouer()); StartCoroutine(Charger());
    }
    RectTransform Boite(string n, Transform p, Vector2 a, Vector2 b, Vector2 pos, Vector2 t) {
        var r = new GameObject(n, typeof(RectTransform)).GetComponent<RectTransform>(); r.SetParent(p, false); r.anchorMin = a; r.anchorMax = b; r.pivot = (a + b) / 2; r.anchoredPosition = pos; r.sizeDelta = t; return r;
    }
    // un mot en bas a droite, souligne d'un trait fin
    CanvasGroup Mot(string texte, Font police, int taille, float gris, out RectTransform boite) {
        var bas = new Vector2(1, 0); boite = Boite(texte, transform, bas, bas, new Vector2(-70, 54), new Vector2(230, 62)); var g = boite.gameObject.AddComponent<CanvasGroup>(); g.blocksRaycasts = false;
        boite.gameObject.AddComponent<Image>().color = new Color(0, 0, 0, .55f * gris);
        var t = Boite("texte", boite, Vector2.zero, Vector2.one, Vector2.zero, Vector2.zero).gameObject.AddComponent<Text>(); t.font = police != null ? police : Resources.GetBuiltinResource<Font>("Arial.ttf"); t.fontSize = taille; t.text = texte; t.alignment = TextAnchor.MiddleCenter; t.color = new Color(1, 1, 1, gris); t.horizontalOverflow = HorizontalWrapMode.Overflow; t.verticalOverflow = VerticalWrapMode.Overflow;
        Boite("trait", boite, Vector2.zero, new Vector2(1, 0), Vector2.zero, new Vector2(0, 2)).gameObject.AddComponent<Image>().color = new Color(.95f, .55f, .15f, gris); return g;
    }
    IEnumerator Jouer() {
        while (SEGMentPath.instance == null || !SEGMentPath.instance.ArePathGenerated()) yield return null;
        v = gameObject.AddComponent<VideoPlayer>(); v.playOnAwake = false; v.renderMode = VideoRenderMode.APIOnly; v.source = VideoSource.Url; v.url = SEGMentPath.instance.GetVideoPath("intro"); v.audioOutputMode = VideoAudioOutputMode.Direct; v.isLooping = false; v.skipOnDrop = false;
        v.errorReceived += (p, m) => { Debug.LogWarning("Intro : " + m); finie = true; }; v.loopPointReached += p => finie = true; v.Prepare();
        for (float t = 0; !v.isPrepared && !finie; t += Mathf.Min(Time.unscaledDeltaTime, .1f)) { if (t > ATTENTE_VIDEO) finie = true; yield return null; }   // pas de video : on passe directement au jeu
        if (finie) yield break;
        if (v.audioTrackCount > 0) v.SetDirectAudioVolume(0, SON * Parametres.Gain); ecran.texture = v.texture; ecran.color = Color.white; v.Play();
    }
    IEnumerator Charger() {
        while (v == null || !(v.frame > 0 || finie)) yield return null;   // la premiere image d'abord
        yield return new WaitForSecondsRealtime(.4f);
        var a = SceneManager.LoadSceneAsync(scene); while (!a.isDone) yield return null;
        while (!JeuAffiche()) yield return null;
        pret = true; if (journal) Debug.Log("INTRO jeu pret a " + v.time.ToString("0.00") + " s de video");
    }
    // pret = l'ecran "Chargement..." du moteur a fini de s'effacer devant le menu
    Main principal; UIManager interf;
    static object Champ(object o, string n) { var f = o.GetType().GetField(n, BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public); return f != null ? f.GetValue(o) : null; }
    bool JeuAffiche() {
        if (principal == null) principal = FindObjectOfType<Main>(); if (interf == null) interf = FindObjectOfType<UIManager>(); if (principal == null || interf == null) return false;
        var fond = Champ(interf, "m_loadingAdvicePanelBg") as Graphic; return (bool)Champ(principal, "m_isClicEnabled") && (bool)Champ(interf, "m_advicePanelHasBeenDisplayed") && (fond == null || fond.canvasRenderer.GetAlpha() < .01f);
    }
    // Echap passe l'introduction : il ne doit pas ouvrir en plus la fenetre "quitter le jeu"
    void LateUpdate() { if (interf == null) return; var q = Champ(interf, "m_exitPanel") as GameObject; if (q != null && q.activeSelf) { q.SetActive(false); if (journal) Debug.Log("INTRO fenetre quitter refermee"); } }
    void Bloquer() { foreach (var c in Camera.allCameras) if (!cameras.ContainsKey(c)) { cameras[c] = c.eventMask; c.eventMask = 0; } }
    void Update() {
        if (journal && Time.unscaledDeltaTime > .15f) Debug.Log("INTRO image figee " + Time.unscaledDeltaTime.ToString("0.00") + " s, video a " + (v != null ? v.time : 0).ToString("0.00"));
        if (sortie) return; Bloquer(); float d = Time.unscaledDeltaTime * 2;
        attente.alpha = Mathf.MoveTowards(attente.alpha, pret ? 0 : .55f + .25f * Mathf.Sin(Time.unscaledTime * 2), d); if (!pret) return;
        bouton.alpha = Mathf.MoveTowards(bouton.alpha, 1, d); bool dessus = RectTransformUtility.RectangleContainsScreenPoint(zone, Input.mousePosition, null); zone.localScale = Vector3.one * (dessus ? 1.06f : 1);
        if (finie || Input.GetKeyDown(KeyCode.Escape) || (dessus && Input.GetMouseButtonUp(0))) { sortie = true; if (journal) Debug.Log("INTRO sortie " + (finie ? "fin de la video" : "passee")); StartCoroutine(Sortir()); }
    }
    IEnumerator Sortir() {
        for (float t = 0; t < 1; t += Time.unscaledDeltaTime / FONDU) { tout.alpha = 1 - t; if (v != null && v.audioTrackCount > 0) v.SetDirectAudioVolume(0, SON * Parametres.Gain * (1 - t)); AudioListener.volume = volume * t; yield return null; }
        AudioListener.volume = volume; foreach (var c in cameras) if (c.Key != null) c.Key.eventMask = c.Value; Destroy(gameObject);
    }
}
