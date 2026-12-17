using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Windows.Forms;
using System.Linq;

[assembly: AssemblyTitle("JCW-STL")]
[assembly: AssemblyProduct("JCW-STL")]
[assembly: AssemblyCompany("JC.WORK")]
[assembly: AssemblyVersion("1.1.1.0")]

internal static class Launcher
{
    [STAThread]
    static int Main(string[] args)
    {
        string app = Assembly.GetExecutingAssembly().Location;
        string root = Path.GetDirectoryName(app);
        string runtime = Environment.GetEnvironmentVariable("JCW_STL_PYTHON");
        if (String.IsNullOrWhiteSpace(runtime))
            runtime = Environment.GetEnvironmentVariable("JCF_STL_PYTHON");
        if (String.IsNullOrWhiteSpace(runtime))
            runtime = Path.Combine(root, ".venv", "Scripts", "pythonw.exe");
        if (!File.Exists(runtime))
            runtime = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles),
                                   "FreeCAD 1.1", "bin", "pythonw.exe");
        try
        {
            if (!File.Exists(runtime))
                throw new FileNotFoundException("需要 FreeCAD 1.1 的 Python 環境，或依 README 設定 JCW_STL_PYTHON。");
            string files = String.Join(" ", args.Where(f => File.Exists(f) &&
                f.EndsWith(".stl", StringComparison.OrdinalIgnoreCase))
                .Select(f => "\"" + Path.GetFullPath(f) + "\""));
            ProcessStartInfo start = new ProcessStartInfo(runtime, "-I -B -X utf8 \"" + app + "\" " + files);
            start.UseShellExecute = false;
            start.CreateNoWindow = true;
            start.WorkingDirectory = Path.GetDirectoryName(runtime);
            using (Process child = Process.Start(start))
            {
                child.WaitForExit();
                if (child.ExitCode == 0) return 0;
                throw new Exception("程式已結束，請檢查 Python、PySide6、NumPy、SciPy、Shapely 及 Pillow。");
            }
        }
        catch (Exception error)
        {
            MessageBox.Show(error.Message, "JCW-STL｜JC.WORK", MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return 1;
        }
    }
}
