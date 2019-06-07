import os
import sys
import subprocess
print (sys.argv[1])
if os.path.exists(sys.argv[1]+'/ClientOneSiliconPkg'):
    plugin_path = sys.argv[1]+'/ClientOneSiliconPkg'
    program = 'TigerLake'

if os.path.exists(sys.argv[1]+'/CometLakeSiliconPkg'):
    plugin_path = sys.argv[1]+'/CometLakeSiliconPkg'
    program = 'CometLake'
print (plugin_path + '/gen_dec.py')
print ( plugin_path + '/SiPkg.dec.template')
p = subprocess.Popen(["py", plugin_path + '/gen_dec.py', plugin_path + '/SiPkg.dec.template', program],
                                 stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT,
                                 shell=True,
                                 universal_newlines=True,
                                 encoding='ascii',
                                 errors="ignore")
os.remove(plugin_path + '/.gitignore')

