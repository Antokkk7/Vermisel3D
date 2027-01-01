// Vermisel 3D en un seul fichier .exe : le jeu et le moteur sont ranges dans l'exe (ressource "jeu.zip").
// Au premier lancement ils sont copies dans %LOCALAPPDATA%\Vermisel3D\VERSION, ensuite le jeu demarre directement.  Fabrique par faire_exe.py
using System; using System.Diagnostics; using System.Drawing; using System.IO; using System.IO.Compression; using System.Linq; using System.Reflection; using System.Runtime.InteropServices; using System.Threading; using System.Windows.Forms;
[assembly: AssemblyTitle("Vermisel 3D")] [assembly: AssemblyProduct("Vermisel 3D")] [assembly: AssemblyVersion(Lanceur.VERSION)] [assembly: AssemblyFileVersion(Lanceur.VERSION)]
static class Lanceur {
    public const string VERSION = "@VERSION@";
    static string dossier = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Vermisel3D", VERSION);
    static Form f; static ProgressBar barre; static Label texte; static string erreur;

    [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr h);

    [STAThread] static void Main(string[] args) {
        bool seul; using (new Mutex(true, "Vermisel3D.Lanceur", out seul)) {
            if (!seul) return;
            Application.EnableVisualStyles();
            f = new Form { Text = "Vermisel 3D", ClientSize = new Size(420, 130), FormBorderStyle = FormBorderStyle.FixedDialog, MaximizeBox = false, MinimizeBox = false, ControlBox = false, StartPosition = FormStartPosition.CenterScreen, BackColor = Color.FromArgb(28, 44, 38), ForeColor = Color.Gainsboro, Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath) };
            f.Controls.Add(new Label { Text = "Vermisel 3D", Font = new Font("Segoe UI", 16), AutoSize = true, Location = new Point(18, 12) });
            f.Controls.Add(texte = new Label { Text = "Le jeu démarre...", Font = new Font("Segoe UI", 9), AutoSize = true, Location = new Point(22, 52) });
            f.Controls.Add(barre = new ProgressBar { Location = new Point(24, 84), Size = new Size(372, 18), Maximum = 1000 });
            f.Shown += (s, e) => new Thread(() => { try { Installer(); Lancer(args); } catch (Exception x) { erreur = x.Message; } f.BeginInvoke((Action)f.Close); }) { IsBackground = true }.Start();
            Application.Run(f);
            if (erreur != null) MessageBox.Show("Le jeu n'a pas pu démarrer.\n\n" + erreur + "\n\nIl faut environ 300 Mo libres sur le disque. Si le problème continue, supprimer ce dossier puis relancer :\n" + dossier, "Vermisel 3D", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }
    static void Installer() {
        using (var z = new ZipArchive(Assembly.GetExecutingAssembly().GetManifestResourceStream("jeu.zip"))) {
            var L = z.Entries.Where(e => e.Name != "").ToList(); long total = L.Sum(e => e.Length), fait = 0; var tampon = new byte[1 << 18];
            // un fichier absent ou incomplet (copie interrompue, antivirus...) est recopie
            foreach (var e in L) {
                string but = Path.Combine(dossier, e.FullName.Replace('/', '\\')); var i = new FileInfo(but);
                if (!i.Exists || i.Length != e.Length) {
                    Directory.CreateDirectory(i.DirectoryName);
                    using (var a = e.Open()) using (var b = File.Create(but + ".tmp")) { int n; while ((n = a.Read(tampon, 0, tampon.Length)) > 0) { b.Write(tampon, 0, n); fait += n; Avance(fait, total, true); } }
                    if (i.Exists) File.Delete(but); File.Move(but + ".tmp", but);
                } else { fait += e.Length; Avance(fait, total, false); }
            }
        }
    }
    static int vu = -1;
    static void Avance(long fait, long total, bool copie) { int v = (int)(1000 * fait / Math.Max(1, total)); if (v == vu) return; vu = v; f.BeginInvoke((Action)(() => { barre.Value = v; if (copie) texte.Text = "Préparation du jeu (une seule fois)..."; })); }
    static void Lancer(string[] args) {
        string jeu = Path.Combine(dossier, "jeu"), moteur = Path.Combine(dossier, "moteur");
        var i = new ProcessStartInfo(Path.Combine(moteur, "SEGMent.exe"), string.Join(" ", args.Select(a => "\"" + a + "\""))) { WorkingDirectory = moteur, UseShellExecute = false };
        i.EnvironmentVariables["SEGMENT_GAME_FOLDER"] = jeu; i.EnvironmentVariables["SEGMENT_GAME_FILE"] = Path.Combine(jeu, "Game.segment");
        var p = Process.Start(i); for (int k = 0; k < 100 && !p.HasExited && p.MainWindowHandle == IntPtr.Zero; k++) { Thread.Sleep(100); p.Refresh(); }
        // le moteur se met en pause s'il n'est pas au premier plan : on lui laisse la place (seule la fenetre active peut le faire)
        if (!p.HasExited && p.MainWindowHandle != IntPtr.Zero) f.Invoke((Action)(() => { f.Hide(); SetForegroundWindow(p.MainWindowHandle); }));
    }
}
