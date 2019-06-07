import os
import sys
print ("Start Gen_Dec_Cleanup")
if os.path.exists(sys.argv[1]+'/ClientOneSiliconPkg'):
    plugin_path = sys.argv[1]+'/ClientOneSiliconPkg'
    program = 'TigerLake'

if os.path.exists(sys.argv[1]+'/CometLakeSiliconPkg'):
    plugin_path = sys.argv[1]+'/CometLakeSiliconPkg'
    program = 'CometLake'
print (plugin_path + '/gen_dec.py')
print ( plugin_path + '/SiPkg.dec.template')
print (plugin_path + '/SiPkg.dec')
#os.remove(plugin_path + '/SiPkg.dec')
