using System;
using System.IO;
using System.IO.Compression;
using System.Text;
using System.Reflection;
using System.Security.Cryptography;
using System.Diagnostics;
using System.Drawing;
using System.Windows.Forms;
using System.Threading.Tasks;

[assembly: AssemblyTitle("GTA V Enhanced 繁體中文（香港書面語）語言包安裝程式")]
[assembly: AssemblyDescription("GTA V Enhanced zh-Hant-HK 0.20 full lexical & semantic checkpoint installer")]
[assembly: AssemblyVersion("0.20.0.0")]
[assembly: AssemblyFileVersion("0.20.0.0")]

internal static class Package {
    internal static string DirectoryPath;

    internal static string Sha(byte[] data) {
        using (var hash = SHA256.Create())
            return BitConverter.ToString(hash.ComputeHash(data)).Replace("-", "").ToLowerInvariant();
    }

    internal static void Extract() {
        byte[] data;
        using (var stream = Assembly.GetExecutingAssembly().GetManifestResourceStream("GTAVHK.Package")) {
            if (stream == null) throw new InvalidDataException("找不到內嵌語言包資料。");
            using (var buffer = new MemoryStream()) {
                stream.CopyTo(buffer);
                data = buffer.ToArray();
            }
        }
        // Replaced by build.ps1 during release build.
        if (Sha(data) != "@PACKAGE_SHA256@")
            throw new InvalidDataException("內嵌語言包校驗碼不符。");

        DirectoryPath = Path.Combine(Path.GetTempPath(), "GTAV-zhHK-setup-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(DirectoryPath);
        string prefix = Path.GetFullPath(DirectoryPath) + Path.DirectorySeparatorChar;

        using (var input = new MemoryStream(data))
        using (var archive = new ZipArchive(input, ZipArchiveMode.Read)) {
            foreach (var entry in archive.Entries) {
                string target = Path.GetFullPath(Path.Combine(DirectoryPath, entry.FullName));
                if (!target.StartsWith(prefix, StringComparison.OrdinalIgnoreCase))
                    throw new InvalidDataException("不安全的壓縮路徑。");
                if (string.IsNullOrEmpty(entry.Name)) {
                    Directory.CreateDirectory(target);
                    continue;
                }
                Directory.CreateDirectory(Path.GetDirectoryName(target));
                using (var source = entry.Open())
                using (var output = File.Create(target))
                    source.CopyTo(output);
            }
        }

        foreach (string line in File.ReadAllLines(Path.Combine(DirectoryPath, "SHA256SUMS.txt"), Encoding.UTF8)) {
            if (string.IsNullOrWhiteSpace(line)) continue;
            int split = line.IndexOf("  ", StringComparison.Ordinal);
            if (split != 64) throw new InvalidDataException("無效的校驗清單格式。");
            string path = Path.GetFullPath(Path.Combine(DirectoryPath, line.Substring(split + 2).Replace('/', Path.DirectorySeparatorChar)));
            if (!path.StartsWith(prefix, StringComparison.OrdinalIgnoreCase) || Sha(File.ReadAllBytes(path)) != line.Substring(0, 64))
                throw new InvalidDataException("壓縮包內檔案完整性檢查失敗：" + line.Substring(split + 2));
        }
    }

    internal static void Cleanup() {
        if (string.IsNullOrEmpty(DirectoryPath)) return;
        string root = Path.GetFullPath(Path.GetTempPath()).TrimEnd(Path.DirectorySeparatorChar) + Path.DirectorySeparatorChar;
        string current = Path.GetFullPath(DirectoryPath);
        if (current.StartsWith(root, StringComparison.OrdinalIgnoreCase) && Path.GetFileName(current).StartsWith("GTAV-zhHK-setup-", StringComparison.Ordinal)) {
            try { Directory.Delete(current, true); } catch (IOException) {} catch (UnauthorizedAccessException) {}
        }
    }

    internal static string QuotePowerShell(string value) {
        return "'" + value.Replace("'", "''") + "'";
    }

    internal static int Run(string mode, string gameRoot, Action<string> output) {
        string script = Path.Combine(DirectoryPath, "installer", "InstallCore.ps1");
        string command = "$ErrorActionPreference='Stop'; [Console]::OutputEncoding=New-Object Text.UTF8Encoding($false); try { & " +
            QuotePowerShell(script) + " -Mode " + QuotePowerShell(mode) + " -GameRoot " + QuotePowerShell(gameRoot) +
            "; exit 0 } catch { [Console]::Error.WriteLine($_.Exception.Message); exit 1 }";
        string encoded = Convert.ToBase64String(Encoding.Unicode.GetBytes(command));
        var start = new ProcessStartInfo(
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.System), "WindowsPowerShell\\v1.0\\powershell.exe"),
            "-NoProfile -NonInteractive -ExecutionPolicy Bypass -EncodedCommand " + encoded);
        start.UseShellExecute = false;
        start.CreateNoWindow = true;
        start.WindowStyle = ProcessWindowStyle.Hidden;
        start.RedirectStandardOutput = true;
        start.RedirectStandardError = true;
        start.StandardOutputEncoding = Encoding.UTF8;
        start.StandardErrorEncoding = Encoding.UTF8;

        using (var process = new Process()) {
            process.StartInfo = start;
            process.OutputDataReceived += (sender, e) => { if (e.Data != null) output(e.Data); };
            process.ErrorDataReceived += (sender, e) => { if (e.Data != null) output(e.Data); };
            process.Start();
            process.BeginOutputReadLine();
            process.BeginErrorReadLine();
            process.WaitForExit();
            return process.ExitCode;
        }
    }
}

internal sealed class InstallerForm : Form {
    readonly TextBox folder = new TextBox();
    readonly TextBox log = new TextBox();
    readonly Button browse = new Button();
    readonly Button install = new Button();
    readonly Button uninstall = new Button();
    readonly Label status = new Label();
    bool busy;

    internal InstallerForm() {
        Text = "GTA V Enhanced 繁體中文（香港書面語）語言包 0.20";
        ClientSize = new Size(780, 560);
        MinimumSize = new Size(796, 599);
        Font = new Font("Microsoft JhengHei UI", 10F);
        StartPosition = FormStartPosition.CenterScreen;

        var title = new Label {
            Text = "GTA V Enhanced 繁體中文（香港書面語）語言包 0.20",
            Font = new Font(Font.FontFamily, 16F, FontStyle.Bold),
            AutoSize = true,
            Location = new Point(24, 20)
        };
        var description = new Label {
            Text = "0.20 詞彙級全面本地化表述檢查點（涵蓋全庫錯譯修正、香港語氣詞彙本地化及編輯尺度統一）\r\n僅限單機故事模式使用；安裝程式絕不修改原版 RPF，亦不會自動啟動遊戲。",
            AutoSize = true,
            Location = new Point(26, 62)
        };
        var label = new Label {
            Text = "遊戲根目錄（內有 GTA5_Enhanced.exe，Steam 1.0.1158.16）",
            AutoSize = true,
            Location = new Point(26, 122)
        };

        string defaultDir = @"C:\Program Files (x86)\Steam\steamapps\common\Grand Theft Auto V Enhanced";
        folder.Text = Directory.Exists(defaultDir) ? defaultDir : @"C:\Program Files\Rockstar Games\Grand Theft Auto V Enhanced";
        folder.SetBounds(28, 150, 608, 30);
        folder.Anchor = AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right;

        browse.Text = "選擇資料夾";
        browse.SetBounds(648, 148, 108, 32);
        browse.Anchor = AnchorStyles.Top | AnchorStyles.Right;
        browse.Click += (sender, e) => {
            using (var dialog = new FolderBrowserDialog { Description = "選擇內有 GTA5_Enhanced.exe 的遊戲根目錄", SelectedPath = folder.Text }) {
                if (dialog.ShowDialog(this) == DialogResult.OK) folder.Text = dialog.SelectedPath;
            }
        };

        install.Text = "安裝 0.20";
        install.SetBounds(28, 200, 180, 40);
        install.Click += async (sender, e) => await Execute("Install");

        uninstall.Text = "還原原版／移除補丁";
        uninstall.SetBounds(224, 200, 246, 40);
        uninstall.Click += async (sender, e) => await Execute("Uninstall");

        status.Text = "等待操作。安裝前請先完全退出遊戲，程式會驗證原版與輸出雜湊。";
        status.AutoSize = true;
        status.Location = new Point(28, 256);

        log.Multiline = true;
        log.ReadOnly = true;
        log.ScrollBars = ScrollBars.Vertical;
        log.SetBounds(28, 288, 728, 200);
        log.Anchor = AnchorStyles.Top | AnchorStyles.Bottom | AnchorStyles.Left | AnchorStyles.Right;

        var footnote = new Label {
            Text = "作者：柔軟的蝦｜非官方語言包｜僅寫入 mods\\ 資料夾，原版檔案維持不變",
            AutoSize = true,
            Location = new Point(28, 512),
            Anchor = AnchorStyles.Left | AnchorStyles.Bottom
        };

        Controls.AddRange(new Control[] { title, description, label, folder, browse, install, uninstall, status, log, footnote });
        FormClosing += (sender, e) => { if (busy) e.Cancel = true; };
    }

    void Append(string line) {
        if (InvokeRequired) { BeginInvoke(new Action<string>(Append), line); return; }
        log.AppendText(line + Environment.NewLine);
    }

    async Task Execute(string mode) {
        if (busy) return;
        string root = folder.Text.Trim();
        if (!File.Exists(Path.Combine(root, "GTA5_Enhanced.exe"))) {
            status.Text = "請選擇正確遊戲根目錄：未找到 GTA5_Enhanced.exe";
            return;
        }
        busy = true;
        install.Enabled = uninstall.Enabled = browse.Enabled = folder.Enabled = false;
        log.Clear();
        status.Text = mode == "Install" ? "正在安裝，請稍候（需驗證約 4 GB 檔案）……" : "正在還原，請稍候……";
        try {
            int result = await Task.Run(() => Package.Run(mode, root, Append));
            status.Text = result == 0
                ? (mode == "Install" ? "安裝完成。請自行啟動單機故事模式測試。" : "還原完成。遊戲已恢復原版。")
                : "操作未完成，請查看下方訊息。";
        } catch (Exception error) {
            Append(error.Message);
            status.Text = "操作未完成，請查看下方原因。";
        } finally {
            busy = false;
            install.Enabled = uninstall.Enabled = browse.Enabled = folder.Enabled = true;
        }
    }
}

internal static class Program {
    [STAThread]
    static int Main(string[] args) {
        try {
            Package.Extract();
            if (args.Length > 0 && args[0] == "--verify-payload") return 0;
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new InstallerForm());
            return 0;
        } catch (Exception error) {
            if (args.Length > 0 && args[0] == "--verify-payload") {
                Console.Error.WriteLine(error.Message);
                return 1;
            }
            MessageBox.Show(error.Message, "GTA V Enhanced 香港繁中語言包 0.20", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        } finally {
            Package.Cleanup();
        }
    }
}
