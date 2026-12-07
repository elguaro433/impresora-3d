' Baja de Thingiverse las novedades (desde 2024) más populares de cada tema, sin ventana.
' Retoma donde lo dejó. El progreso queda en biblioteca\thingiverse\novedades.log
Set fso = CreateObject("Scripting.FileSystemObject")
carpeta = fso.GetParentFolderName(WScript.ScriptFullName)
Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = carpeta
sh.Run "cmd /c set PYTHONIOENCODING=utf-8 && python """ & carpeta & "\thingiverse.py"" novedades 25 >> """ & carpeta & "\biblioteca\thingiverse\novedades.log"" 2>&1", 0, False
