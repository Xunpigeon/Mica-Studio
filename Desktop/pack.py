from zipfile import ZipFile
with ZipFile('dist/MicaStudio-Portable-0.4.2-x64.zip','w',8,compresslevel=6) as z:
    z.write('dist/portable/MicaStudio.exe','Mica Studio Portable/MicaStudio.exe')
    z.write('Desktop/Portable.txt','Mica Studio Portable/使用说明.txt')
with ZipFile('dist/Mica-Toy.zip','w',8) as z:
    z.write('index.html','index.html')
