' Abre el programa «Biblioteca 3D» sin ventana negra.
Set fso = CreateObject("Scripting.FileSystemObject")
carpeta = fso.GetParentFolderName(WScript.ScriptFullName)
Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = carpeta
sh.Run "pythonw """ & carpeta & "\biblioteca3d.py""", 0, False
