import os
import sys
import subprocess
import re
if sys.platform != "darwin":
    from pathlib import Path, PureWindowsPath

#
# Support Functions
#
def import_bash_helper():
    if sys.platform == "darwin":
        bashrc_path = os.path.abspath(os.environ["bashhome"] + "/.bashrc")
    else:
        bashrc_path = os.path.abspath(os.environ["bashhome"][2:] + "/.bashrc")
    logfile = open(bashrc_path, "r")
    loglines = logfile.readlines()
    logfile.close()
    return loglines

def help_specific_function( function , bashrc_lines):
    usage = ''
    parameters = ''
    description = ''
    description2 = ''

    for index, line in enumerate(bashrc_lines):
        if re.match(re.compile('# Parameters*'),line):
            parameters = line.replace('# Parameters: ','')

        if re.match(re.compile('# Usage*'),line):
            usage = line.replace('# Usage: ','')

        if re.match(re.compile('# Description\: *'),line):
            description = line.replace('# Description: ','')

        if re.match(re.compile('# Description2*'),line):
            description2 = line.replace('# Description2: ','')

        if re.match(re.compile('function.+\(\)'),line):
            if function in line:
                print(line.strip('\n').replace('function ','').strip('{'))

                if usage != '':
                    print('\t usage: \t')
                    print('\t \t '+ usage.strip('#'))
                    usage = ''
                if parameters != '':
                    print('\t parameters: \t')
                    print('\t \t '+ parameters.strip('#'))
                    parameters = ''
                if description != '':
                    print('\t description:')
                    print('\t \t '+ description.strip('#').strip('\n'))
                    description = ''
                if description2 != '':
                    print('\t \t '+ description2.strip('#').strip('\n'))
                    description2 = ''
                print('\n')

def print_all_help( bashrc_lines ):
    usage = ''
    parameters = ''
    description = ''
    description2 = ''

    for index, line in enumerate(bashrc_lines):
        if re.match(re.compile('# Parameters*'),line):
            parameters = line.replace('# Parameters: ','')

        if re.match(re.compile('# Usage*'),line):
            usage = line.replace('# Usage: ','')

        if re.match(re.compile('# Description\: *'),line):
            description = line.replace('# Description: ','')

        if re.match(re.compile('# Description2*'),line):
            description2 = line.replace('# Description2: ','')

        if re.match(re.compile('function.+\(\)'),line):
            print(line.strip('\n').replace('function ','').strip('{'))

            if usage != '':
                print('\t usage: \t')
                print('\t \t '+ usage.strip('#'))
                usage = ''
            if parameters != '':
                print('\t parameters: \t')
                print('\t \t '+ parameters.strip('#'))
                parameters = ''
            if description != '':
                print('\t description:')
                print('\t \t '+ description.strip('#').strip('\n'))
                description = ''
            if description2 != '':
                print('\t \t '+ description2.strip('#').strip('\n'))
                description2 = ''
            print('\n')

def print_help_content( function ):
    bashrc_lines = import_bash_helper()

    if function != '':
        help_specific_function( function, bashrc_lines)
    else:
        print_all_help(bashrc_lines)

#
# Main Execution Flow
#
command = 0
function = ''

if len(sys.argv) > 1:
    command = sys.argv[1]

if len(sys.argv) > 2:
    function = sys.argv[2]

if command == 'f':
    print_help_content(function)

if command == 'n':
    bashrc_path = os.environ["base"]
    bashrc_lines = import_bash_helper()

    print('Navigation Shortcuts:')
    print('Command \t \t Description \n')
    for index, line in enumerate(bashrc_lines):
        if re.match(re.compile('^\s*alias'),line):
            if re.match(re.compile('.*cd'),line):
                helpline = line.strip('\t').strip('\n').replace('$base', bashrc_path)

                #search for environmental variables other than base in the path
                m = re.search(re.compile('\$.+'),helpline)
                if m:
                    variable = m.string[m.start(0):m.end(0)].split("/")[0].strip('\'').strip('\"')
                    print(helpline.replace('    alias ', ' ').replace('="cd', '     \t \t').replace(variable, os.environ[variable.strip('$').strip('\'')]).replace('\'','').replace('\"',''))
                else:
                    print(helpline.replace('    alias ', ' ').replace('="cd', '     \t \t').replace('\'','').replace('\"',''))

if command == 'a':
    bashrc_path = os.environ["base"]
    bashrc_lines = import_bash_helper()
### use command line to call alias command and get all installed aliases then parse that output
    print('List Tool Aliases:')
    print('Alias \t \t Description \n')
    for index, line in enumerate(bashrc_lines):
        if re.match(re.compile('^\s*alias'),line):
            if not re.match(re.compile('.*cd'),line):
                helpline = line.strip('\t').strip('\n').replace('$base', bashrc_path)

                #search for environmental variables other than base in the path
                m = re.search(re.compile('\$.+'),helpline)
                if m:
                    variable = m.string[m.start(0):m.end(0)].split("/")[0].strip('\'').strip('\"')
                    #print(helpline.replace('    alias ', ' ').replace('="cd', '     \t \t').replace(variable, os.environ[variable.strip('$').strip('\'')]).replace('\'','').replace('\"',''))
                    print(helpline)
                else:
                    print(helpline.replace('    alias ', ' ').replace('="cd', '     \t \t').replace('\'','').replace('\"',''))
