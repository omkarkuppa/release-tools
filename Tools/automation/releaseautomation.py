import os
import shutil

#######################################
#                ARLH
#######################################

basedir = os.getcwd()
# Downloads
#os.system('git clone https://github.com/intel-innersource/firmware.boot.uefi.iafw.customerenabling.arl-h-generic-full.git')
#POC with personal (RelAutomation) repo using ARLH code. Based on acceptance by dev team, script will be modified properly and extended
#TBD: Remove RelAutomation and add proper folder

os.system('git clone https://github.com/omkarkuppa/RelAutomation.git')
os.system('git clone https://github.com/intel-innersource/firmware.boot.uefi.iafw.devops.ci.cr.tools.git')

# Variables
startcommit = 0
endcommit = 0

# Get Start commit from innersource repo
#os.chdir('firmware.boot.uefi.iafw.customerenabling.arl-h-generic-full')
os.chdir('RelAutomation')
os.system('git log -n 2' + ' > temp_RN.log')
logfile = open('temp_RN.log', "r")
logdata = logfile.readlines()
logfile.close()
os.remove('temp_RN.log')
for line in logdata:
    if line.find('Original commit hash') != -1:  
        startcommit = line.split('Original commit hash:',1)[1].strip()
        break
        
# Get end commit from source
source = os.path.join(basedir,'Intel')
os.chdir(source)
os.system('git checkout platform/meteorlake_program')
os.system('git pull')
endcommit = os.popen('git rev-parse HEAD').read()

#Export command
#target = os.path.join(basedir,'firmware.boot.uefi.iafw.customerenabling.arl-h-generic-full')
target = os.path.join(basedir,'RelAutomation')
#print(source)
#print(startcommit)
#print(endcommit)
#print(target)
#print(os.getcwd())

os.chdir(basedir)
os.chdir('firmware.boot.uefi.iafw.devops.ci.cr.tools//xpg-tools//GitExport')
shutil.copy("..//..//..//firmware.boot.uefi.iafw.customerenabling.release-tools//Tools//INI_Files//ARLH//ClientIntelRepo_ARL.ini","./IniFiles")
cmd  = "python gitexport.py -c ./IniFiles/ClientIntelRepo_ARL.ini -q -s {} -t {} -B {} -E {}".format(source,target,startcommit,endcommit)
print(cmd)
os.system(cmd)

#push to innersource
os.chdir(target)
os.system('git push origin')

os.chdir(basedir)
#os.system('rmdir /s /q firmware.boot.uefi.iafw.customerenabling.arl-h-generic-full')
os.system('rmdir /s /q RelAutomation')
os.system('rmdir /s /q firmware.boot.uefi.iafw.devops.ci.cr.tools')