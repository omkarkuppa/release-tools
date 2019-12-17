import os
import sys
import subprocess

print (os.system('cd'))

bashprofile_file_name = os.path.expanduser('~\\.bash_profile')
bashrc_file_name = os.path.expanduser('~\\.bashrc')
bashconfig_file_name = os.path.expanduser('~\\bash_helper_config.xml')

pwd = os.popen('cd').read()
bashrc_path = str(pwd).strip('\n') + '\\.bashrc '
bashconfig_path = str(pwd).strip('\n') + '\\bash_helper_config.xml '

def write_file_contents(filename, attributes, content_lines):

	with open(filename, attributes) as f:
		for item in content_lines:
			f.write("%s" % item)

def install():
    if not os.path.exists(bashrc_file_name):
        os.system('cp '+ bashrc_path.strip('\n') + bashrc_file_name)

    if not os.path.exists(bashconfig_file_name):
        os.system('cp '+ bashconfig_path.strip('\n') + bashconfig_file_name)

    if not os.path.exists(bashprofile_file_name):
        try:
            with open(bashprofile_file_name, 'w+') as file:
                file.writelines('#BashHelper start \n')
                file.writelines('test -f /c/Users/$(whoami)/.bashrc && . /c/Users/$(whoami)/.bashrc \n')
                file.writelines('#BashHelper end \n')
                file.close()
        except IOError:
            print('File is not accessible')
    else:
        try:
            file = open(bashprofile_file_name, 'a')
            file.writelines('#BashHelper start \n')
            file.writelines('test -f /c/Users/$(whoami)/.bashrc && . /c/Users/$(whoami)/.bashrc \n')
            file.writelines('#BashHelper end \n')
        except IOError as e:
            print(e.errno + e.strerror)
            print('File is not accessible')

    print('Please confirm your tool locations with defaults.')
    os.system('notepad ' + bashconfig_file_name)

def update():
    if os.path.exists(bashrc_file_name + '.last'):
        os.system('rm ' + ' ' + bashrc_file_name + '.last')

    if os.path.exists(bashrc_file_name):
        os.system('mv '+ bashrc_file_name + ' ' + bashrc_file_name + '.last')

    if not os.path.exists(bashrc_file_name):
        os.system('cp '+ bashrc_path.strip('\n') + bashrc_file_name)

    print('Bash Helper is updated. A copy of the last version is saved here: '+ bashrc_file_name + '.last')

def remove():
    skip = False
    if os.path.exists(bashprofile_file_name):
        new_lines = []
        os.system('mv '+ bashprofile_file_name + ' ' + bashprofile_file_name + '.bak')

        try:
            file = open(bashprofile_file_name + '.bak', 'r')
            file_contents = file.readlines()

        except IOError as e:
            print(e.errno + e.strerror)
            print('File is not accessible')

        for line in file_contents:
            if '#BashHelper start' in line:
                skip = True
            if not skip:
                new_lines.append(line)
            if '#BashHelper end' in line:
                skip = False
        write_file_contents(bashprofile_file_name, 'w+', new_lines)

    if os.path.exists(bashrc_file_name):
        os.system('rm ' + bashrc_file_name)

    if os.path.exists(bashconfig_file_name):
        os.system('rm ' + bashconfig_file_name)
    print("Bash Helper Successfully removed")

#
# Main Execution Flow
#
command = 0
if len(sys.argv) > 1:
    command = sys.argv[1]
    print( command )
if sys.platform == "darwin":
    sys.exit()

if command == 'install':
    install()
if command == 'update':
    update()
if command == 'remove':
    remove()