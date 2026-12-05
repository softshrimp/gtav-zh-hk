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

[assembly: AssemblyTitle("GTA V Enhanced 繁體中文（香港化）語言包安裝程式")]
[assembly: AssemblyDescription("GTA V Enhanced zh-Hant-HK 1.3 full Hong Kong retranslation installer")]
[assembly: AssemblyVersion("1.3.0.0")]
[assembly: AssemblyFileVersion("1.3.0.0")]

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
    readonly TextBox tosBox = new TextBox();
    readonly CheckBox tosAccept = new CheckBox();
    readonly TextBox log = new TextBox();
    readonly Button browse = new Button();
    readonly Button install = new Button();
    readonly Button uninstall = new Button();
    readonly Label status = new Label();
    bool busy;

    internal InstallerForm() {
        Text = "GTA V Enhanced 繁體中文（香港化）語言包 1.3";
        ClientSize = new Size(800, 700);
        MinimumSize = new Size(816, 739);
        Font = new Font("Microsoft JhengHei UI", 10F);
        StartPosition = FormStartPosition.CenterScreen;
        try {
            var exeIcon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
            if (exeIcon != null) Icon = exeIcon;
        } catch {}

        var title = new Label {
            Text = "GTA V Enhanced 繁體中文（香港化）語言包 1.3",
            Font = new Font(Font.FontFamily, 16F, FontStyle.Bold),
            AutoSize = true,
            Location = new Point(24, 20)
        };
        var description = new Label {
            Text = "1.3 全量對話順序前文後理覆核正式版（100% 覆核 1,985 批／111,871 行對白，修正 4,271 處上下文誤譯，保留富蘭克林／小富）\r\n僅限單機故事模式使用；安裝程式絕不修改原版 RPF，亦不會自動啟動遊戲。",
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
        folder.SetBounds(28, 150, 628, 30);
        folder.Anchor = AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right;

        browse.Text = "選擇資料夾";
        browse.SetBounds(668, 148, 108, 32);
        browse.Anchor = AnchorStyles.Top | AnchorStyles.Right;
        browse.Click += (sender, e) => {
            using (var dialog = new FolderBrowserDialog { Description = "選擇內有 GTA5_Enhanced.exe 的遊戲根目錄", SelectedPath = folder.Text }) {
                if (dialog.ShowDialog(this) == DialogResult.OK) folder.Text = dialog.SelectedPath;
            }
        };

        var tosLabel = new Label {
            Text = "使用條款及免責聲明（TOS）— 安裝前必須閱讀並勾選同意",
            Font = new Font(Font.FontFamily, 9.5F, FontStyle.Bold),
            AutoSize = true,
            Location = new Point(26, 194)
        };

        tosBox.Multiline = true;
        tosBox.ReadOnly = true;
        tosBox.ScrollBars = ScrollBars.Vertical;
        tosBox.BackColor = SystemColors.Window;
        tosBox.Font = new Font("Microsoft JhengHei UI", 9F);
        tosBox.SetBounds(28, 220, 748, 128);
        tosBox.Anchor = AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right;
        tosBox.Text = string.Join(Environment.NewLine, new[] {
            "1. 非官方社群作品：本語言包由「柔軟的蝦」製作，與 Rockstar Games 或 Take-Two Interactive 無任何關聯；遊戲本體、商標及原版資產權利均屬原權利人所有。",
            "2. 僅限單機故事模式（Story Mode）：嚴禁於 GTA Online 啟用任何 .rpf／mods\\／ASI 模組；進入線上模式前必須先點選「還原原版／移除補丁」並移除第三方載入器，因違規導致 BattlEye 封鎖等後果由使用者自行承擔。",
            "3. 檔案處理與安全性：安裝程式僅唯讀比對 Steam 1.0.1158.16 原版檔案並將差量補丁寫入 mods\\ 副本，絕不改動原版 RPF；本安裝包亦不含任何原版遊戲檔案或第三方 .asi/.dll 載入器。",
            "4. 無擔保條款（AS IS）：本軟體按「現狀」免費提供，作者不對未來遊戲更新相容性、其他第三方模組衝突或存檔損失作任何明示或暗示擔保；建議安裝前自行備份存檔。",
            "5. 版權與使用限制：本專案之原創工具、詞彙規則與全面重譯文本由「柔軟的蝦」保留所有權利；禁止未經授權之商業販賣、去署名轉載或二次打包。"
        });

        tosAccept.Text = "我已閱讀並同意上述使用條款及免責聲明（確認僅於單機故事模式使用）";
        tosAccept.AutoSize = true;
        tosAccept.Checked = false;
        tosAccept.Location = new Point(28, 356);
        tosAccept.CheckedChanged += (sender, e) => {
            if (!busy) install.Enabled = tosAccept.Checked;
        };

        install.Text = "安裝 1.3";
        install.Enabled = false;
        install.SetBounds(28, 396, 180, 40);
        install.Click += async (sender, e) => await Execute("Install");

        uninstall.Text = "還原原版／移除補丁";
        uninstall.Enabled = true;
        uninstall.SetBounds(224, 396, 246, 40);
        uninstall.Click += async (sender, e) => await Execute("Uninstall");

        status.Text = "等待操作。請先閱讀並勾選同意使用條款（TOS），安裝前亦請完全退出遊戲。";
        status.AutoSize = true;
        status.Location = new Point(28, 450);

        log.Multiline = true;
        log.ReadOnly = true;
        log.ScrollBars = ScrollBars.Vertical;
        log.SetBounds(28, 482, 748, 168);
        log.Anchor = AnchorStyles.Top | AnchorStyles.Bottom | AnchorStyles.Left | AnchorStyles.Right;

        var footnote = new Label {
            Text = "作者：柔軟的蝦｜非官方語言包｜僅寫入 mods\\ 資料夾，原版檔案維持不變",
            AutoSize = true,
            Location = new Point(28, 666),
            Anchor = AnchorStyles.Left | AnchorStyles.Bottom
        };

        Controls.AddRange(new Control[] {
            title, description, label, folder, browse,
            tosLabel, tosBox, tosAccept,
            install, uninstall, status, log, footnote
        });
        FormClosing += (sender, e) => { if (busy) e.Cancel = true; };
    }

    void Append(string line) {
        if (InvokeRequired) { BeginInvoke(new Action<string>(Append), line); return; }
        log.AppendText(line + Environment.NewLine);
    }

    async Task Execute(string mode) {
        if (busy) return;
        if (mode == "Install" && !tosAccept.Checked) {
            status.Text = "請先閱讀並勾選同意使用條款及免責聲明（TOS）。";
            return;
        }
        string root = folder.Text.Trim();
        if (!File.Exists(Path.Combine(root, "GTA5_Enhanced.exe"))) {
            status.Text = "請選擇正確遊戲根目錄：未找到 GTA5_Enhanced.exe";
            return;
        }
        busy = true;
        install.Enabled = uninstall.Enabled = browse.Enabled = folder.Enabled = tosAccept.Enabled = false;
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
            tosAccept.Enabled = true;
            install.Enabled = tosAccept.Checked;
            uninstall.Enabled = browse.Enabled = folder.Enabled = true;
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
            MessageBox.Show(error.Message, "GTA V Enhanced 香港繁中語言包 1.3", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        } finally {
            Package.Cleanup();
        }
    }
}
