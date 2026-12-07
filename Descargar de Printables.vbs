' Baja de Printables (la web de Prusa) los modelos más populares desde 2024 de cada tema, sin ventana.
' Retoma donde lo dejó. El progreso queda en biblioteca\printables\printables.log
Set fso = CreateObject("Scripting.FileSystemObject")
carpeta = fso.GetParentFolderName(WScript.ScriptFullName)
Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = carpeta
sh.Run "cmd /c set PYTHONIOENCODING=utf-8 && python """ & carpeta & "\printables.py"" 25 >> """ & carpeta & "\biblioteca\printables\printables.log"" 2>&1", 0, False
