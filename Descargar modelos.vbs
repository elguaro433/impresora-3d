' Sigue bajando los modelos de Thingiverse sin ventana (retoma donde lo dej??).
' El progreso queda en biblioteca\thingiverse\descarga.log
Set fso = CreateObject("Scripting.FileSystemObject")
carpeta = fso.GetParentFolderName(WScript.ScriptFullName)
Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = carpeta
sh.Run "cmd /c set PYTHONIOENCODING=utf-8 && python """ & carpeta & "\thingiverse.py"" 50 >> """ & carpeta & "\biblioteca\thingiverse\descarga.log"" 2>&1", 0, False
