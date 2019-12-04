echo "BashHelper Start" 
#
#rev 0.9.5.0 Bash Helper
#

#
# Changes in revision
#

#
# Todo
# - add Nuke function to generate nuke payload and send to a repo
# - make getmrc getsic getversion work in current working directory, not just apple and iafw repos
# -    Custom navigation commands
# -    Helper file
#     Generate a text file that can be open in the screen
#     Display test on bash window
# -    External build command
# -    Rename arax  (and debug why it didnâ€™t work on always machine)
# -    Uninstall bash helper
# -    Optimize load time
# -    Bash helper upgrade should preserve our configurations and only upgrade the features


#
#rev 0.9.5.0 Bash Helper
#
#add support for installer, custom config locations, config xml input, navigation

#
# rev 0.9.2.0
#
# added configuration file support to make it easy for anyone to install and update as new functions 
# show up.
# 
#

#
# rev 0.9.1.4
#
# Fixed many functions, added arax to diff unstaged changes or diff between 2 branches or commits
# lots of cleanup
# 
#

#
# rev 0.9.1.3
#
# added abstractions for all helper tools to handle spreadsheets, markdown, gitlog, text editing, diffing
# lots of cleanup
# made getmrc, getsic, getversion work in apple and iafw repos
#

#
#rev 0.9.1.2
#
# fixed scrub to take parameters scrub() rebases changes between master and staging, scrub 1 2 rebases between ref 1 and ref 2
# fixed version to open BiosId.evn rather than open folder containing it and changed to getversion
# added shortcut to open gitexport.py in notepad gepy
# added shortlog() git log $1..$2 > gitlog="$base/logs" then open in text editor
# added getsic() function input first letter of program getsic c,t,i,cm
# added mrc() function for mrc c,t,i opens mrcversion.h and changed to getmrc
# removed mrcc, mrci, mrct
# added lastrelease c,t,i to open last release notes for program
# added apple github urls aliases ghtgl ghicl ghcnl ghaml
# added base64 convert convertb64()
# added apply patch to apply patch from $base/patches dir on current repo
# added open HSD-ES cheat sheet for filing RCRs
#

#rev 0.9.1.1
#
# Added scrub function Usage: scrub() calls rb $(revlist master staging) to scrub commit messages for last export
#

#rev 0.9.1.0
#
# added newsh and newsh k to MAC
#

#rev 0.9.1.0
#
# added release function Usage: CB program(c,t,i) version_number1 version_number2
#

#rev 0.9.0.5
#
# fixed CB function Usage: CB program(c,t,i) version_number1 version_number2
#

#rev 0.9.0.4
#
# Added tag function Usage: tag version_number hash -> git tag BIOS_Version_version_number hash
#

#
# Initial Setup Considerations
#

# Proxy to get outside intel
export https_proxy="http://proxy-us.intel.com:911"

#Config Key
export BashHelperKey="1"

if [ -f /c/Users/$(whoami)/custom_path ] || [ -f /Users/$(whoami)/custom_path ]
then
    # read non-standard path for xmlprofile parse
if [ -f /c/Users/$(whoami)/custom_path ]
then
    input="/c/Users/$(whoami)/custom_path"
    else
        input="/Users/$(whoami)/custom_path"
    fi

    while IFS= read -r line
    do
      echo "Custom base: $line"
      export tempbase="$line"
    done < "$input"
    export xmlpath="$tempbase/client_sil_code-ccg-bios-release-tool/Tools/BashHelper/Third\ Party\ Tools"

elif [ -f /usr/local/bin/xmlstarlet ]
    then
        export xmlpath=/usr/local/bin

elif [ -f /c/git-source/client_sil_code-ccg-bios-release-tool/Tools/BashHelper/Third\ Party\ Tools/xml.exe ]
    then
        export xmlpath="/c/git-source/client_sil_code-ccg-bios-release-tool/Tools/BashHelper/Third\ Party\ Tools"

elif [ ! -f /c/git-source/client_sil_code-ccg-bios-release-tool/Tools/BashHelper/Third\ Party\ Tools/xml.exe ]
    then
        echo "xmlstarlet tool is not present in default location: \n"
        echo "If needed, download from http://xmlstar.sourceforge.net/download.php or brew install xmlstarlet \n"
		
	while true; do
		read -p "Did you download the client_sil_code-ccg-bios-release-tool repository to a different place than /c/git-source?" yn
		case $yn in
			[Yy]* ) read -p "Please enter the location where you downloaded client_sil_code-ccg-bios-release-tool repository:" tempbase;
                   echo "Custom biostool base: $tempbase";
                   export xmlpath="$tempbase/client_sil_code-ccg-bios-release-tool/Tools/BashHelper/Third\ Party\ Tools";
                   echo $tempbase > /c/Users/$(whoami)/custom_path;
            break;;
			[Nn]* ) return;;
			* ) echo "Please answer yes or no.";;
		esac
	done
fi

alias xmlparse="$xmlpath/xml.exe"

if [ -f /c/Users/$(whoami)/custom_config ] || [ -f /Users/$(whoami)/custom_config ]
then
if [ -f /c/Users/$(whoami)/custom_config ]
then
    # read non-standard path for config
    input="/c/Users/$(whoami)/custom_config"
    else
        # read non-standard path for config
        input="/Users/$(whoami)/custom_config"    
    fi

    while IFS= read -r line
    do
      echo "Custom config path: $line"
      export custom_config_path=$line
    done < "$input"
    eval configpath="$custom_config_path"
else
    if [[ ! -f /c/Users/$(whoami)/bash_helper_config.xml ]] && [[ ! -f /Users/$(whoami)/git-source/src/bash_helper_config.xml ]]
    then
        echo "bash_helper_config is missing from default location: \n"
        echo "~/bash_helper_config.xml \n"
        echo "Please go to client_sil_code-ccg-bios-release-tool repository \n"
        echo "and run client_sil_code-ccg-bios-release-tool/Tools/BashHelper/Install.py" 
        return
    else
        if [ -f /c/Users/$(whoami)/bash_helper_config.xml ]
        then
        export configpath="/c/Users/$(whoami)"
        else
            export configpath="/Users/$(whoami)/git-source/src"
        fi
    fi
fi

    export bh_config="$configpath/bash_helper_config.xml" 

# Help Function: usage: fixpaths <environmental_var_with_path> Parameters: Environmental Variable containing a path
    function fixpaths() {
        local _output=$1
		eval _input=\$$_output
		#echo $_input
        if [[ $_input == *":/"* ]]
            then
                #echo "It's there!"
		        eval $_output="'/${_input//:}'"
				#eval display=\$$_output
				#echo $display
            fi
    }

# Help Function: usage: makewinpath <environmental_var_with_path> Parameters: Environmental Variable containing a path
    function makewinpath() {
        local _output=$1
		eval _input=\$$_output
		#echo $_input
		fixpaths _input
		eval $_output=$(echo $_input |  sed 's/^\///' | sed 's/\//\\\\/g' | sed 's/^./\0:/')
		#eval display=\$$_output
	#echo $display         
	}

export profile=$(xmlparse sel -t -v "/DATA/USER/PROFILE[Key /@V=$BashHelperKey]/OS/@V" \
             -o "|" -t -v "/DATA/USER/PROFILE[Key /@V=$BashHelperKey]/idsid/@V" \
			 -o "|" -t -v "/DATA/USER/PROFILE[Key /@V=$BashHelperKey]/passw/@V" \
			 -o "|" -t -v "/DATA/USER/PROFILE[Key /@V=$BashHelperKey]/networkshare/@V" \
			 -o "|" -t -v "/DATA/USER/PROFILE[Key /@V=$BashHelperKey]/difftool/@V" \
			 -o "|" -t -v "/DATA/USER/PROFILE[Key /@V=$BashHelperKey]/texttool/@V" \
			 -o "|" -t -v "/DATA/USER/PROFILE[Key /@V=$BashHelperKey]/gitvisualtool/@V" \
			 -o "|" -t -v "/DATA/USER/PROFILE[Key /@V=$BashHelperKey]/markdowntool/@V" \
			 -o "|" -t -v "/DATA/USER/PROFILE[Key /@V=$BashHelperKey]/base/@V" \
			 -o "|" -t -v "/DATA/USER/PROFILE[Key /@V=$BashHelperKey]/inihome/@V" \
			 -o "|" -t -v "/DATA/USER/PROFILE[Key /@V=$BashHelperKey]/bashhome/@V" $bh_config)

    OS_TYPE=$(echo $profile | cut -d '|' -f1 )
#
# Tool selections
#

if [ "$OS_TYPE" == MAC ]
then
    export toolopen="open -a"
    export excel="Microsoft\ Excel"
    export word="Microsoft\ Word"
else
    export toolopen=""
    export excel="start excel"
    export word="start winword"
fi #end [ "$OS_TYPE" == MAC ]


alias spreadsheettool="$toolopen $excel"
    eval my_idsid=$(echo $profile | cut -d '|' -f2 )
    export passw=$(echo $profile | cut -d '|' -f3 )
    export networkshare=$(echo $profile | cut -d '|' -f4 )

	alias difftool=$(echo $profile | cut -d '|' -f5 )
	alias texttool="$toolopen $(echo $profile | cut -d '|' -f6 )"
	alias gitvisualtool="$toolopen $(echo $profile | cut -d '|' -f7 )"
	alias markdowntool="$toolopen $(echo $profile | cut -d '|' -f8 )"
	
	eval base=$(echo $profile | cut -d '|' -f9 )
	eval inihome=$(echo $profile | cut -d '|' -f10 )
	eval bashhome=$(echo $profile | cut -d '|' -f11 )
export bashhome=$bashhome

	
    fixpaths base
    fixpaths inihome
    fixpaths bashhome

    export gitlog_networkshare=""


    #
    # Re-used items
    #
    export bv="BIOS_Version_"

    #
    # Add main git source directory here along with any other non-standard locations
    #
    #    base
    #     |-CB_Check
    #     |-Ext_Check
    #     |-GitLogReleases
    #     |-client_sil_code-ccg-bios-release-tool
    #     |-staginglogs
#     |-logs
    #     |-patches
    #     |-crtools

        export gitlog="$base/logs"
        export relnotesbase="$base/Git_Release_Notes"
        export gitlogcsv="$base/GitLogReleases"
        export CB_Targ="$base/CB_Check/"
        export crtools="$base/crtools/iafw-cr-tools"

    if [ "$OS_TYPE" == MAC ]
    then
        source ~/.git-bash-for-mac.sh #setup bash or git on mac   #setup git bash env for mac shell

        # Add path location for Util override
        export PATH=$myutils:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:/Applications/Araxis\ Merge.app/Contents/Utilities:$PATH

        export myutils="/Users/$my_idsid/MyUtils"
        export src="$base/src" #location of IniFiles

    else
        export src="/c/src" 
        export relnotesbase="/c/Users/$my_idsid/Documents/Enabling/Git_Release_Notes"
        export gitlogcsv="$gitlog_networkshare/git-source/GitLogReleases"

    fi #end [ "$OS_TYPE" == MAC ]

    #
    # jump to last folder, if closed in non home folder
    #
    if [ ! -f "$base/newsh_path" ]; then
        echo "New Instance"
    else
        # Return to last path from new shell op
        input="$base/newsh_path"
        while IFS= read -r line
        do
          echo "Last location: $line"
          cd $line
        done < "$input"
        rm $base/newsh_path
    fi

    #
    # Add re-used paths here for easy maintainence
    #
        #Apple repos
        export baseAML="client_sil_code_ccg-aml-kc"
        #export baseICL="client_sil_code-icl_prod"
        export baseICL="CCG-ICL-APPLE"
        export baseCNL="client_sil_code-ccg-cr-all-intel"
        export baseTGL="client_sil_code-ccg-tgl-pss"
        export baseCML="client_sil_code-ccg-cml-kc"

        #ROW repos
        export baseCMROW="client_sil_code-ccg-cr-cml-intel"
        export baseCROW="client_sil_code-ccg-cr-cnl-intel"
        export baseIROW="client_sil_code-ccg-cr-icl-intel"
        export baseTROW="client_sil_code-ccg-cr-tgl-intel"
        export baseTSIC="client_sil_code-ccg-cr-tgl-sic"

    #
    # Specific Program shortcuts
    #
        alias textedit=texttool
        alias browser="chrome"

    if [ "$OS_TYPE" == MAC ]
    then
        alias actpy="source /Users/$my_idsid/python3/bin/activate"
        alias dact="deactivate"
        alias oe="open ."

        alias chrome="/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome"
        
        alias checkbashmac="difftool ~/.bash_profile ~/git-source/src/.bash_profile_mac"
        alias checkbash="difftool ~/.bash_profile $base/client_sil_code-ccg-bios-release-tool/Tools/BashHelper/.bashrc"
        alias checkbashconfig="difftool $bashhome/bash_helper_config.xml $base/client_sil_code-ccg-bios-release-tool/Tools/BashHelper/bash_helper_config.xml"
        alias checkini="difftool $inihome/IniFiles $crtools/xpg-tools/GitExport/IniFiles"  
        alias bookmarks="cp '/Users/$my_idsid/git-source/src/Bookmarks.bak' '/Users/$my_idsid/Library/Application Support/Google/Chrome/Default/Bookmarks'"
        alias showfiles="defaults write com.apple.finder AppleShowAllFiles YES; killall Finder /System/Library/CoreServices/Finder.app"
        alias connectgit="open 'smb://$my_idsid:$passw@$networkshare/git-source'"

    else
        alias python36="/c/python36/python.exe"
        alias backstop="python36 $base/client_sil_code-ccg-bios-release-tool/Tools/Backstop/BackStopTool.py"
        alias oe="explorer.exe /e root, ."

        alias chrome="'/c/Program Files (x86)/Google/Chrome/Application/chrome.exe'"
        alias checkbash="difftool $bashhome/.bashrc $base/client_sil_code-ccg-bios-release-tool/Tools/BashHelper/.bashrc"
        alias checkbashconfig="difftool $bashhome/bash_helper_config.xml $base/client_sil_code-ccg-bios-release-tool/Tools/BashHelper/bash_helper_config.xml"
        alias checkbashmac="difftool $bashhome/.bashrc $bashhome/.bash_profile_mac"
        alias checkini="difftool $inihome/IniFiles $crtools/xpg-tools/GitExport/IniFiles"
        alias bookmarks="cp '/C/Users/$my_idsid/AppData/Local/Google/Chrome/User Data/Default/Bookmarks' $src/Bookmarks.bak"
        alias connectgit="net use Z: '\\\\$networkshare\\git-source' "
        alias dconnectgit="net use Z: //delete"

    fi #end [ "$OS_TYPE" == MAC ]

# Help Function: usage: oet <folder_path> Parameters: path to folder you want to open in explorer OET(open explorer to)
function oet() {
	    export target=$1
	    if [ "$OS_TYPE" == MAC ]
        then
	        open $1
	    else
		    makewinpath target
		    explorer.exe /e root, "$target"
	    fi
	}
    #
    # File ShortCuts
    #
    if [ "$OS_TYPE" == MAC ]
    then
        alias bashrc="textedit ~/.bash_profile"
        alias bashconfig="textedit $base/src/bash_helper_config.xml"
        alias gepy="textedit '$crtools/xpg-tools/GitExport/gitexport.py'"
        else
        alias bashrc="textedit $bashhome/.bashrc"
        alias bashconfig="textedit $bashhome/bash_helper_config.xml"
        alias gepy="textedit '$crtools/xpg-tools/GitExport/gitexport.py'"
        alias rcr="start /c/Users/$my_idsid/Documents/Enabling/HSD-ES_CheatSheet.pptx"
    fi #end [ "$OS_TYPE" == MAC ]

    #
    # Source Code Shortcuts
    #
    if [ "$OS_TYPE" == MAC ]
    then
        alias AMLG="browser https://teamforge-amr-01.devtools.intel.com/ctf/code/projects.iafw/git/scm.kabylake/tree"
        alias IAFW="browser https://teamforge-amr-01.devtools.intel.com/ctf/code/projects.iafw/repositories"
        alias CSIL="browser https://teamforge-amr-01.devtools.intel.com/sf/projects/client_sil_code/"
    else
        alias AMLG="browser --new-window  --profile-directory='Profile 1' https://teamforge-amr-01.devtools.intel.com/ctf/code/projects.iafw/git/scm.kabylake/tree"
        alias IAFW="browser --new-window  --profile-directory='Profile 1' https://teamforge-amr-01.devtools.intel.com/ctf/code/projects.iafw/repositories"
        alias CSIL="browser --new-window  --profile-directory='Profile 1' https://teamforge-amr-01.devtools.intel.com/sf/projects/client_sil_code/"
    fi #end [ "$OS_TYPE" == MAC ]

    #
    # Github URLS
    #
        #Apple Repositories
        export ghcmla="https://github.com/otcshare/CCG-CML-APPLE.git"
        export ghicla="https://github.com/otcshare/CCG-ICL-APPLE.git"
        export ghtgla="https://github.com/otcshare/CCG-TGL-APPLE.git"
        export ghcnla="https://github.com/otcshare/CCG-APPLE-Intel.git"
        export ghamla="https://github.com/otcshare/CCG-AML-APPLE.git"
        export ghkbla="https://github.com/otcshare/CCG-KBL-APPLE.git"

        #ROW Repositories
        export ghcrow="https://github.com/otcshare/CCG-CNLCFL-Generic-FULL.git"
        export ghirow="https://github.com/otcshare/CCG-ICL-Generic-FULL.git"
        export ghtrow="https://github.com/otcshare/CCG-TGL-Generic-FULL.git"
        export ghcmrow="https://github.com/otcshare/CCG-CML-Generic-FULL.git"

        export ghcsic="https://github.com/otcshare/CCG-CNLCFL-Generic-SiC.git"
        export ghisic="https://github.com/otcshare/CCG-ICL-Generic-SiC.git"
        export ghtsic="https://github.com/otcshare/CCG-TGL-Generic-SiC.git"
        export ghcmsic="https://github.com/otcshare/CCG-CML-Generic-SiC.git"


    #
    #Navigation Shortcuts
    #
        alias GH="cd $base"
        alias CNL="cd '$base/CNL/Intel'"
        alias ICL="cd '$base/ICL/Intel'"
        alias TGL="cd '$base/C1S/Intel'"
        alias C1S="cd '$base/C1S/Intel'"
        alias CML="cd '$base/CML/Intel'"
        alias AML="cd '$base/KBL/KBL'"
        
        alias GE="cd '$crtools/xpg-tools/GitExport'"
        alias IPC="cd '$crtools/xpg-tools/IpClean'"
        
        alias CNLA="cd '$base/$baseCNL'"
        alias TGLA="cd '$base/$baseTGL'"
        alias ICLA="cd '$base/$baseICL'"
        alias AMLA="cd '$base/$baseAML'"

        alias EDK="cd '$base/CCG-Generic-Edk2'"
        alias TIANO="cd '$base/edk2'"
        alias EDK_TF="cd '$base/client_sil_code-ccg-cr-edk2'"
        alias EDK_CR="cd $base/Edk2Platforms_IAFW/Edk2"

        alias EDKP="cd '$base/CCG-Generic-EDK2Platforms'"
        alias TIANOP="cd '$base/edk2-platforms'"
        alias EDKP_TF="cd '$base/client_sil_code-ccg-cr-edk2'"
        alias EDKP_CR="cd $base/Edk2Platforms_IAFW/Edk2Platforms"

        alias CMLA="cd '$base/$baseCML'"
        alias CROW="cd '$base/$baseCROW'"
        alias IROW="cd '$base/$baseIROW'"
        alias CMROW="cd '$base/$baseCMROW'"
        alias TROW="cd '$base/$baseTROW'"
        alias TSIC="cd $base/$baseTSIC"

        alias INI="cd $inihome/IniFiles"
        alias LOGS="cd '$base/logs'"
        alias PATCH="cd $base/patches"
        alias RN="cd $base/CCG-CNLCFL-SiCReleaseNote"
        alias CRT="cd $crtools"
        alias MF="cd $base/Manifests/iafw-cr-manifest"
        alias shlog="oet '$base/staginglogs'"
        alias patch="cd $base/patches"    
        alias biostool="cd $base/client_sil_code-ccg-bios-release-tool"
        alias scripts="cd $base/ScriptDevelopment"
        
    if [ "$OS_TYPE" == MAC ]
    then
        alias ini="oet $base/src/IniFiles"
        alias src="cd $base/src/"

    else
        alias ini="oet '$inihome/IniFiles'"
        alias src="cd $src"

    fi #end [ "$OS_TYPE" == MAC ]

    #
    # Git Shortcuts
    #
    alias stagb="git checkout -b staging"
    alias stagd="git branch -D staging"
    alias mater="git checkout master"
    alias master="git checkout master"
    alias staging="git checkout staging"
    alias tagd="git log --tags --simplify-by-decoration --pretty='format:%ai %d'"
    alias status="git status"
	
# Help Function: usage: setconfig <config_var_name> <value_to_write> Parameters: (1) the profile variable name (2) the value to set
    function setconfig() {
	    xmlparse ed -O --inplace -u "/DATA/USER/PROFILE[Key /@V=$BashHelperKey]/$1/@V" -v "$2" $bh_config
	}

# Help Function: usage: getconfig <config_var_name> Parameters: (1) the profile variable name
    function getconfig() {
	    echo $(xmlparse sel -t -v "/DATA/USER/PROFILE[Key /@V=$BashHelperKey]/$1/@V" $bh_config)
	}
	
# Help Function: usage: dummprofile Parameters: None
	function dumpprofile() {
	    echo "Key = $BashHelperKey"
		echo "OS = $OS_TYPE"
		echo "idsid = $my_idsid"
	echo "passw = $passw"        
		echo "base = $base"
		echo "bashhome = $bashhome"
		echo "inihome = $inihome"
		echo "difftool = $(alias | grep difftool= )"
		echo "texttool = $(alias | grep texttool= )"
		echo "markdowntool = $(alias | grep markdowntool= )"
		echo "networkshare = $networkshare"
		echo "gitvisualtool = $(alias | grep gitvisualtool= )"
	}

# Help Function: usage: setgitdiff Parameters: None, Sets git diff to beyond compare default
    function setgitdiff() {
        git config --global diff.tool bc
        git config --global difftool.bc.cmd "'c:/program files (x86)/beyond compare 3/bcompare.exe' "\$LOCAL" "\$REMOTE""
    }

# Help Function: usage: arax Parameters: None Opens diff of unstaged changes in a git repo in the default tool
function arax() {
        export elipsis=".."
        if [[ $1 == 'b' ]]
        then
            export elipsis="..."
        fi
        if [[ $1 != '' ]]
        then
            echo $1$elipsis$2
            git difftool --dir-diff $1$elipsis$2
        else
            git difftool --dir-diff
        fi
    } 

# Help Function: usage: tagfinder optional:<partial substring of tag> Parameters: (1) a part of the tag name to search for
    function tagfinder() {
        if [[ $1 != '' ]]
        then
            git tag | grep --ignore-case $1
        else
            git tag
        fi
    }

# Help Function: usage: branchfinder optional:<partial substring of branch> Parameters: (1) a part of the branch name to search for
    function branchfinder() {
        if [[ $1 != '' ]]
        then
            git branch -a | grep --ignore-case $1
        else
            git branch -a
        fi
        
    }


    alias tf="tagfinder"
    alias bf="branchfinder"

# Help Function: usage: nav Parameters: None Returns list of navigation shortcuts
function nav() {

    echo "Navigation Shortcuts: 
        GH:         (Git Home)      default: ($base)

        base refers to $base
        CNL:        (IAFW CNL/CFL)  default: base/CNL/Intel
        ICL:        (IAFW ICL)      default: base/ICL/Intel
        TGL:        (IAFW TGL)      default: base/C1S/Intel
        C1S:        (IAFW C1S)      default: base/C1S/Intel
        CML:        (IAFW CML)      default: base/CML/Intel
        AML:        (IAFW AML)      default: base/KBL/KBL
        KBL:        (IAFW KBL)      default: base/KBL/KBL

        CNLA:       (APL CNL)       default: base/$baseCNL
        ICLA:       (APL ICL)       default: base/$baseICL
        CMLA:       (APL CML)       default: base/$baseCML
        AMLA:       (APL AML)       default: base/$baseAML
        TGLA:       (APL TGL)       default: base/$baseTGL

        EDK:        (OTC EDK2)      default: base/edk2
        TIANO:      (OTC EDK2)      default: base/CCG-Generic-Edk2
        EDK2_TF:    (OTC EDK2)      default: base/client_sil_code-ccg-cr-edk2

        CROW:       (ROW CNL)       default: base/$baseCROW
        IROW:       (ROW ICL)       default: base/$baseIROW
        CMROW:      (ROW CML)       default: base/$baseCMROW
        TROW:       (ROW TGL)       default: base/$baseTROW
        TSIC:       (ROW TSIC)      default: base/$baseTSIC

        crtools refers to $crtools
        GE:         (GitExport)     default: crtools/xpg-tools/GitExport
        IPC:        (IpClean)       default: crtools/xpg-tools/IpClean
        INI:        (GitExport)     default: $src/IniFiles
        LOGS:       (IpClean)       default: base/logs
        PATCH:      (GitExport)     default: base/patches
        REVIEW:     (IpClean)       default: base/CCG-CNLCFL-SiCReleaseNote
    "
    } #end nav function

# Help Function: usage: tag <tag name> <hash> Parameters: (1) tag name (2) hash to tag
function tag() {
        git tag "$bv${1:0:${#1}}" $2
    } 

# Help Function: usage: ck <hash/tag/branch> or <b_version #> Parameters: item to checkout
function ck() {
	if [[ $1 == b_* ]]
        then
		git checkout "$bv${1:2:${#1}}"
            export bv="BIOS_Version_"
        else
            git checkout $1
        fi
    } 

# Help Function: usage: shortlog <hash1> <hash2> Parameters: (1) start hash (2) end hash
function shortlog() {
        git log "$1".."$2" > $gitlog/"$1".."$2".txt
        textedit $gitlog/"$1".."$2".txt&
    } 

    #
    # function takes base64 patch file from gerrit and converts to .patch in same directory
    #
# Help Function: usage: cb64 <base64 file> optional: <output_name> Parameters: (1) base64 (2) name of output file
function cb64() {
        if [ "$2" == '' ]
        then
            base64 --decode $1 > "$1.patch"
        else
            base64 --decode $1 > "$2.patch" 
        fi
    } 

    #
    # function applies patch from patches location on current repo
    #
# Help Function: usage: applypatch <patchfilename_in_patches_folder> Parameters: (1) patch file to apply 
function applypatch() {
        git apply "$base/patches/$1"
    } 

    #
    # Open folder to check BIOS version of currently checked out repo
    #
function getversion() {
        if [ $1 == t ]
        then
            export temptgl="$baseTGL"
            if [[ $PWD == *"/C1S/"* ]]
            then 
                export baseTGL="C1S"
            fi
            textedit "$base/$baseTGL/Intel/TigerLakeBoardPkg/BiosId.env"
            export baseTGL=$temptgl
        fi
        if [ $1 == i ]
        then
            export temptgl="$baseICL"
            if [[ $PWD == *"/ICL/"* ]]
            then 
                export baseICL="ICL"
            fi
            textedit "$base/$baseICL/Intel/IceLakePlatSamplePkg/Tools/GenBiosId/BiosId.env"
            export baseICL=$temptgl
        fi
        if [ $1 == c ]
        then
            export temptgl="$baseCNL"
            if [[ $PWD == *"/CNL/"* ]]
            then 
            export baseCNL="CNL/Intel"
            fi
            textedit "$base/$baseCNL/CannonLakePlatSamplePkg/Tools/GenBiosId/BiosId.env"
            export baseCNL=$temptgl
        fi
        if [ $1 == cm ]
        then
            export temptgl="$baseCML"
            if [[ $PWD == *"/CML/"* ]]
            then 
            export baseCML="CML/Intel"
            fi
            textedit "$base/$baseCML/CometLakePlatSamplePkg/Tools/GenBiosId/BiosId.env"
            export baseCML=$temptgl
        fi
        if [ $1 == a ]
        then
            export temptgl="$baseAML"
            if [[ $PWD == *"/KBL/"* ]]
            then 
            export baseAML="KBL/KBL"
            fi
            textedit "$base/$baseAML/KabyLakePlatSamplePkg/Tools/GenBiosId/BiosId.env"
            export baseAML=$temptgl
        fi
    }

    #
    # Open dec to get SiC Version
    #
function getsic() {
        if [ $1 == t ]
        then
            export temptgl="$baseTGL"
            if [[ $PWD == *"/C1S/"* ]]
            then 
                export baseTGL="C1S"
                export template=".template"
            fi
            textedit "$base/$baseTGL/Intel/ClientOneSiliconPkg/SiPkg.dec$template"
            export baseTGL=$temptgl
            export template=""
        fi
        if [ $1 == i ]
        then
            export temptgl="$baseICL"
            if [[ $PWD == *"/ICL/"* ]]
            then 
                export baseICL="ICL"
            fi
            if [ "$OS_TYPE" == WIN ]
            then
                textedit -n$(grep -Fn 'Silicon Reference Code versions' "$base/$baseICL/Intel/IceLakeSiliconPkg/SiPkg.dec" | cut -f1 -d:) "$base/$baseICL/Intel/IceLakeSiliconPkg/SiPkg.dec"
            else
                textedit "$base/$baseICL/Intel/IceLakeSiliconPkg/SiPkg.dec"
            fi 
            export baseICL=$temptgl
        fi
        if [ $1 == c ]
        then
            export temptgl="$baseCNL"
            if [[ $PWD == *"/CNL/"* ]]
            then 
            export baseCNL="CNL/Intel"
            fi
            if [ "$OS_TYPE" == WIN ]
            then
            textedit -n$(grep -Fn 'Silicon Reference Code versions' "$base/$baseCNL/CannonLakeSiliconPkg/SiPkg.dec" | cut -f1 -d:) "$base/$baseCNL/CannonLakeSiliconPkg/SiPkg.dec"
            else
                textedit "$base/$baseCNL/CannonLakeSiliconPkg/SiPkg.dec"
            fi 
            export baseCNL=$temptgl
        fi
        if [ $1 == cm ]
        then
            export temptgl="$baseCML"
            if [[ $PWD == *"/CML/"* ]]
            then 
            export baseCML="CML/Intel"
            export template=".template"
            fi

            if [ "$OS_TYPE" == WIN ]
            then
            textedit -n$(grep -Fn 'Silicon Reference Code versions' "$base/$baseCML/CometLakeSiliconPkg/SiPkg.dec$template" | cut -f1 -d:) "$base/$baseCML/CometLakeSiliconPkg/SiPkg.dec$template"
            else
                textedit "$base/$baseCML/CometLakeSiliconPkg/SiPkg.dec$template"
            fi 

            export baseCML=$temptgl
            export template=""
        fi
    }

    #
    # Open MrcVersion.h to get MRC version
    #
function getmrc() {
        if [ $1 == t ]
        then
            export temptgl="$baseTGL"
            if [[ $PWD == *"/C1S/"* ]]
            then 
            export baseTGL="C1S"
            fi
            textedit "$base/$baseTGL/Intel/ClientOneSiliconPkg/IpBlock/MemoryInit/Tgl/LibraryPrivate/PeiMemoryInitLib/Source/Include/MrcVersion.h"
            export baseTGL=$temptgl
        fi
        if [ $1 == i ]
        then
            export temptgl="$baseICL"
            if [[ $PWD == *"/ICL/"* ]]
            then 
            export baseICL="ICL"
            fi
            textedit "$base/$baseICL/Intel/IceLakeSiliconPkg/SystemAgent/MemoryInit/LibraryPrivate/PeiMemoryInitLib/Source/Include/MrcVersion.h"
            export baseICL=$temptgl
        fi
        if [ $1 == c ]
        then
            export temptgl="$baseCNL"
            if [[ $PWD == *"/CNL/"* ]]
            then 
            export baseCNL="CNL/Intel"
            fi
            textedit "$base/$baseCNL/CannonLakeSiliconPkg/SystemAgent/MemoryInitCfl/Library/Private/PeiMemoryInitLib/Source/Include/MrcVersion.h"
            export baseCNL=$temptgl
        fi
        if [ $1 == cm ]
        then
            export temptgl="$baseCML"
            if [[ $PWD == *"/CML/"* ]]
            then 
            export baseCML="CML/Intel"
            fi
            textedit "$base/$baseCML/CometLakeSiliconPkg/SystemAgent/MemoryInitCml/LibraryPrivate/PeiMemoryInitLib/Source/Include/MrcVersion.h"
            export baseCML=$temptgl
        fi
    }

    #
# Kill all open bash shells
    #
    if [ "$OS_TYPE" == WIN ]
    then
function ka() {
    declare -a stack
    for pid in $(ps -ef | grep bin/bash | sort -k5 | awk '{print $2}'); do echo $pid; stack=($pid "${stack[@]}");done
    for i in ${stack[@]}; do echo $i; kill $i ; done
    exit
    }

    fi #end [ "$OS_TYPE" == WIN ]

    #
    # counts # of commits between 2 commits
    #
function revlist () {
        git rev-list --count $1..$2
    }

    #
    # rebases commits between 2 tags and allows changing of commit messages
    #
function rb() {
        git rebase -i $2~$(revlist $1 $2)
    }

    #
    # opens up git log between two tags and also sets up rebase operation to select commits that need log message updates
    #
function scrub () {
    if [ "$1" == '' ]
    then
        prettylog master staging > $gitlog/scrub.log
        backstop $gitlog/scrub.log false
        mv ReportText.txt $gitlog/ReportText.text
        textedit $gitlog/ReportText.text&
        rb master staging
    else
        shortlog $1 $2
        rb $1 $2
    fi
    }

    #
    # Applies patch from patches folder under Git Home dir to current repo
    #
function applypatch () {
        git apply "$base/patches/$1"
    }

    #
    # Open new bash shell and optional kill current  
    #
function newsh() {

        echo $PWD > $base/newsh_path
    if [ "$OS_TYPE" == WIN ]
    then
        if [ "$1" == k ]
        then
            cd "/c/Program Files/Git"
            ./git-bash.exe& 
            exit
        else
            export ret=$PWD
            cd "/c/Program Files/Git"
            ./git-bash.exe&
        fi
        cd $ret
    else 
        if [ "$1" == k ]
        then
            open -a Terminal ~/git-source
            exit
        else
            export ret=$PWD
            open -a Terminal ~/git-source
        fi
        cd $ret
    fi #end [ "$OS_TYPE" == WIN ]
    }

alias newshell="newsh"
alias ns="newsh"

    #
    # Open git graphical log window for current workind directory
    #
function log() {
    if [ "$OS_TYPE" == WIN ]
    then
        #todo things with parameters like $1 such as
        gitvisualtool /command:log /path:.
    else
        gitvisualtool .
    fi #end [ "$OS_TYPE" == WIN ]
    }

    #
    # Clone Client_Sil_Code repos often used
    #
function clone() {
        if [ $1 == t ]
        then
            git clone ssh://$my_idsid@git-amr-2.devtools.intel.com:29418/$baseTGL
        fi
        if [ $1 == i ]
        then
            git clone https://github.com/otcshare/CCG-ICL-APPLE.git
        fi
        if [ $1 == c ]
        then
            git clone ssh://$my_idsid@git-amr-2.devtools.intel.com:29418/$baseCNL
        fi
        if [ $1 == cm ]
        then
            git clone ssh://$my_idsid@git-amr-2.devtools.intel.com:29418/$baseCML
        fi
        if [ $1 == a ]
        then
            git clone ssh://$my_idsid@git-amr-10.devtools.intel.com:29418/client_sil_code_ccg-aml-kc
        fi
        if [ $1 == 'af' ]
        then
            git clone ssh://$my_idsid@git-amr-1.devtools.intel.com:29418/client_sil_code-ccg-aml-apple-full
        fi
        if [ $1 == crow ]
        then
            git clone ssh://$my_idsid@git-amr-4.devtools.intel.com:29418/$baseCROW
        fi
        if [ $1 == irow ]
        then
            git clone ssh://$my_idsid@git-amr-2.devtools.intel.com:29418/$baseIROW
        fi
        if [ $1 == cmrow ]
        then
            git clone ssh://$my_idsid@git-amr-2.devtools.intel.com:29418/$baseCMROW
        fi
        if [ $1 == trow ]
        then
            git clone ssh://$my_idsid@git-amr-1.devtools.intel.com:29418/$baseTROW
        fi
        if [ $1 == tsic ]
        then
            git clone ssh://$my_idsid@git-amr-1.devtools.intel.com:29418/$baseTSIC
        fi
        if [ $1 == tiano ]
        then
            git clone https://github.com/tianocore/edk2.git
        fi
        if [ $1 == edk_otc ]
        then
            git clone https://github.com/otcshare/CCG-Generic-Edk2.git
	fi    
        if [ $1 == edk_tf ]
        then
            git clone ssh://$my_idsid@git-amr-7.devtools.intel.com:29418/client_sil_code-ccg-cr-edk2.git
	fi    
        if [ $1 == review ]
        then
            git clone https://github.com/otcshare/CCG-CNLCFL-SiCReleaseNote.git
	fi    
    }

    #
    # Open Apple radar provided in param 1 in chrome
    #
function radar() {
	browser https://chirp.apple.com/problem/$1
    }

    #
    # calls edkrepo sync
    #
function sync() {
        if [[ $1 == u ]]
        then
            edkrepo sync --update-local-manifest
        else
            edkrepo sync
        fi
    }

    if [ "$OS_TYPE" == WIN ]
    then
    #
    # Use EDK REPO to update to latest tip of tree or update all repos
    #
    function update() {
        if [ $1 == t ]
        then
            TGL
            master
            edkrepo sync
        fi
        if [ $1 == i ]
        then
            ICL
            master
            edkrepo sync
        fi
        if [ $1 == c ]
        then
            CNL
            ck CNLBranch
            edkrepo sync
        fi
        if [ $1 == a ]
        then
            AML
            master
            edkrepo sync
        fi
        if [ $1 == cm ]
        then
            CML
            ck CMLBranch
            edkrepo sync
        fi
        if [ $1 == all ]
        then
            #AML
            #master
            #edkrepo sync --update-local-manifest
            CNL
            ck CNLBranch
            edkrepo sync --update-local-manifest
            #ICL
            #master
            #edkrepo sync --update-local-manifest
            TGL
            master
            edkrepo sync --update-local-manifest
            CML
            ck CMLBranch
            edkrepo sync --update-local-manifest
        fi
    }
    else 
function update() {
        if [ $1 == t ]
        then
            TGL
            master
            actpy
            edkrepo sync
            dact
        fi
        if [ $1 == i ]
        then
            ICL
            master
            actpy
            edkrepo sync
            dact
        fi
        if [ $1 == c ]
        then
            CNL
            ck CNLBranch
            actpy
            edkrepo sync
            dact
        fi
        if [ $1 == a ]
        then
            AML
            master
            actpy
            edkrepo sync
            dact
        fi
        if [ $1 == all ]
        then
            #AML
            #master
            #actpy
            #edkrepo sync --update-local-manifest
            actpy
            CNL
            ck CNLBranch
            edkrepo sync --update-local-manifest
            ICL
            master
            edkrepo sync --update-local-manifest
            TGL
            master
            edkrepo sync --update-local-manifest
            dact 
        fi
    }
    fi #end [ "$OS_TYPE" == WIN ]

    #//TODO make this work on MAC
    if [ "$OS_TYPE" == WIN ]
    then
function ipclean() {
        export ret=$PWD
        IPC
        if [ $1 == t ]
        then
            /c/python36/python.exe ipclean.py -c ./IniFiles/ipclean_TigerLake.ini -l log.txt -B $base/C1S/Intel -O $base/C1S/Intel_cl
        fi
        if [ $1 == i ]
        then
            /c/python36/python.exe ipclean.py -c ./IniFiles/ipclean_IceLake.ini -l log.txt -B $base/ICL/Intel -O $base/ICL/Intel_cl
        fi
        if [ $1 == c ]
        then
            /c/python36/python.exe ipclean.py -c ./IniFiles/ipclean_CannonLake.ini log.txt -B $base/CNL/Intel -O $base/CNL/Intel_cl
        fi
        cd $ret
    }
    fi #end [ "$OS_TYPE" == WIN ]

    #
    #Usage CB program v1 v2 (optional c to use commit vs BIOS_Version_x)
    # Usage: CB program(c,t,i) version_number1 version_number2
    #
function CB(){

        #
        # export local variables
        #
        export  CB_Base=$PWD
        export  two=1
        export  three=1

        #ICL
        if [ $1 == i ]
        then
            export CB_SI="IceLakeSiliconPkg"
            export CB_Me="Me"
            export CB_Amt="Amt"
            export  CB_Base="$PWD/Intel"
        fi

        # TGL
        if [ $1 == t ]
        then
            export CB_SI="ClientOneSiliconPkg"
            export CB_Amt="Amt"
            export CB_Me="IpBlock/Me"
            export  CB_Base="$PWD/Intel"
        fi
        # CNL
        if [ $1 == c ]
        then
            export CB_SI="CannonLakeSiliconPkg"
            export CB_Amt="Me"
            export CB_Me="Me"
        fi
        # CML
        if [ $1 == cm ]
        then
            export CB_SI="CometLakeSiliconPkg"
            export CB_Amt="Me"
            export CB_Me="Me"
        fi


        if [ ! -d $CB_Targ/$2 ]
        then
        echo "$2 not exists"
        export  two=0
        #
        # Start creating directories in Target location for $2
        #
        mkdir -p $CB_Targ/$2/$CB_SI/Include/ConfigBlock/
        mkdir -p $CB_Targ/$2/$CB_SI/$CB_Amt/Include/ConfigBlock/
        mkdir -p $CB_Targ/$2/$CB_SI/Cpu/Include/ConfigBlock/

        if [ $1 != t ]
        then
            mkdir -p $CB_Targ/$2/$CB_SI/$CB_Me/Include/ConfigBlock/
        else
            mkdir -p $CB_Targ/$2/$CB_SI/Include/ConfigBlock/Me
        fi
            mkdir -p $CB_Targ/$2/$CB_SI/Pch/Include/ConfigBlock/
            mkdir -p $CB_Targ/$2/$CB_SI/SystemAgent/Include/ConfigBlock/
        if [ $1 != c ]
        then
            mkdir -p $CB_Targ/$2/$CB_SI/Tbt/Include/ConfigBlock/
        fi

            mkdir -p $CB_Targ/$2/$CB_SI/$CB_Amt/Library/DxeAmtPolicyLib/
            mkdir -p $CB_Targ/$2/$CB_SI/$CB_Amt/Library/PeiAmtPolicyLib/
            mkdir -p $CB_Targ/$2/$CB_SI/Cpu/Library/PeiCpuPolicyLib/
            mkdir -p $CB_Targ/$2/$CB_SI/$CB_Me/Library/DxeMePolicyLib/
            mkdir -p $CB_Targ/$2/$CB_SI/$CB_Me/Library/PeiMePolicyLib/
            mkdir -p $CB_Targ/$2/$CB_SI/Pch/Library/DxePchPolicyLib/
            mkdir -p $CB_Targ/$2/$CB_SI/Pch/Library/PeiPchPolicyLib/
            mkdir -p $CB_Targ/$2/$CB_SI/SystemAgent/Library/DxeSystemAgentPolicyLib/
            mkdir -p $CB_Targ/$2/$CB_SI/SystemAgent/Library/PeiSystemAgentPolicyLib/
        if [ $1 != c ]
        then
            mkdir -p $CB_Targ/$2/$CB_SI/Tbt/Library/DxeITbtPolicyLib/
            mkdir -p $CB_Targ/$2/$CB_SI/Tbt/Library/PeiITbtPolicyLib/
        fi

        fi

        if [ ! -d $CB_Targ/$3 ]
        then
        echo "$3 not exists"
        export  three=0
        #
        # Start creating directories in Target location for $3
        #
            mkdir -p $CB_Targ/$3/$CB_SI/Include/ConfigBlock/
            mkdir -p $CB_Targ/$3/$CB_SI/$CB_Amt/Include/ConfigBlock/
            mkdir -p $CB_Targ/$3/$CB_SI/Cpu/Include/ConfigBlock/
        if [ $1 != t ]
        then
            mkdir -p $CB_Targ/$3/$CB_SI/$CB_Me/Include/ConfigBlock/
        else
            mkdir -p $CB_Targ/$3/$CB_SI/Include/ConfigBlock/Me
        fi
            mkdir -p $CB_Targ/$3/$CB_SI/Pch/Include/ConfigBlock/
            mkdir -p $CB_Targ/$3/$CB_SI/SystemAgent/Include/ConfigBlock/
        if [ $1 != c ]
        then
            mkdir -p $CB_Targ/$3/$CB_SI/Tbt/Include/ConfigBlock/
        fi
            mkdir -p $CB_Targ/$3/$CB_SI/$CB_Amt/Library/DxeAmtPolicyLib/
            mkdir -p $CB_Targ/$3/$CB_SI/$CB_Amt/Library/PeiAmtPolicyLib/
            mkdir -p $CB_Targ/$3/$CB_SI/Cpu/Library/PeiCpuPolicyLib/
            mkdir -p $CB_Targ/$3/$CB_SI/$CB_Me/Library/DxeMePolicyLib/
            mkdir -p $CB_Targ/$3/$CB_SI/$CB_Me/Library/PeiMePolicyLib/
            mkdir -p $CB_Targ/$3/$CB_SI/Pch/Library/DxePchPolicyLib/
            mkdir -p $CB_Targ/$3/$CB_SI/Pch/Library/PeiPchPolicyLib/
            mkdir -p $CB_Targ/$3/$CB_SI/SystemAgent/Library/DxeSystemAgentPolicyLib/
            mkdir -p $CB_Targ/$3/$CB_SI/SystemAgent/Library/PeiSystemAgentPolicyLib/
        if [ $1 != c ]
        then
            mkdir -p $CB_Targ/$3/$CB_SI/Tbt/Library/DxeITbtPolicyLib/
            mkdir -p $CB_Targ/$3/$CB_SI/Tbt/Library/PeiITbtPolicyLib/
        fi

        fi

        if [ $two != 1 ]
        then
        echo "[ two != 1 ]"
        #
        # Check out $2 and copy over config blocks
        #
        if [[ $4 != c* ]]
        then
            echo "$bv$2"
            #ICL
            if [ $1 == i ]
            then
                echo "workaround disable" #rm /c/git-source/client_sil_code-icl_prod/Intel/IceLakePlatSamplePkg/Features/Hsti/HstiIhvDxe/SecurePCHConfiguration.c #remove later ToDo
            fi
            ck "$bv$2"
        else
            #ICL
            if [ $1 == i ]
            then
                echo "workaround disable" #rm /c/git-source/client_sil_code-icl_prod/Intel/IceLakePlatSamplePkg/Features/Hsti/HstiIhvDxe/SecurePCHConfiguration.c #remove later ToDo
            fi
            ck $2
        fi

            cp -r $CB_Base/$CB_SI/Include/ConfigBlock $CB_Targ/$2/$CB_SI/Include/
            cp -r $CB_Base/$CB_SI/$CB_Amt/Include/ConfigBlock $CB_Targ/$2/$CB_SI/$CB_Amt/Include/
            cp -r $CB_Base/$CB_SI/Cpu/Include/ConfigBlock $CB_Targ/$2/$CB_SI/Cpu/Include/
        if [ $1 != t ]
        then
            cp -r $CB_Base/$CB_SI/$CB_Me/Include/ConfigBlock $CB_Targ/$2/$CB_SI/$CB_Me/Include/
        fi
            cp -r $CB_Base/$CB_SI/Pch/Include/ConfigBlock $CB_Targ/$2/$CB_SI/Pch/Include/
            cp -r $CB_Base/$CB_SI/SystemAgent/Include/ConfigBlock $CB_Targ/$2/$CB_SI/SystemAgent/Include/
        if [ $1 != c ]
        then
            cp -r $CB_Base/$CB_SI/Tbt/Include/ConfigBlock $CB_Targ/$2/$CB_SI/Tbt/Include/
        fi

            cp -r $CB_Base/$CB_SI/$CB_Amt/Library/DxeAmtPolicyLib/ $CB_Targ/$2/$CB_SI/$CB_Amt/Library/
            cp -r $CB_Base/$CB_SI/$CB_Amt/Library/PeiAmtPolicyLib/ $CB_Targ/$2/$CB_SI/$CB_Amt/Library/
            cp -r $CB_Base/$CB_SI/Cpu/Library/PeiCpuPolicyLib/ $CB_Targ/$2/$CB_SI/Cpu/Library/
            cp -r $CB_Base/$CB_SI/$CB_Me/Library/DxeMePolicyLib/ $CB_Targ/$2/$CB_SI/$CB_Me/Library/
            cp -r $CB_Base/$CB_SI/$CB_Me/Library/PeiMePolicyLib/ $CB_Targ/$2/$CB_SI/$CB_Me/Library/
            cp -r $CB_Base/$CB_SI/Pch/Library/DxePchPolicyLib/ $CB_Targ/$2/$CB_SI/Pch/Library/
            cp -r $CB_Base/$CB_SI/Pch/Library/PeiPchPolicyLib/ $CB_Targ/$2/$CB_SI/Pch/Library/
            cp -r $CB_Base/$CB_SI/SystemAgent/Library/DxeSAPolicyLib/ $CB_Targ/$2/$CB_SI/SystemAgent/Library/
            cp -r $CB_Base/$CB_SI/SystemAgent/Library/PeiSAPolicyLib/ $CB_Targ/$2/$CB_SI/SystemAgent/Library/
        if [ $1 != c ]
        then
            cp -r $CB_Base/$CB_SI/Tbt/Library/DxeITbtPolicyLib/ $CB_Targ/$2/$CB_SI/Tbt/Library/
            cp -r $CB_Base/$CB_SI/Tbt/Library/PeiITbtPolicyLib/ $CB_Targ/$2/$CB_SI/Tbt/Library/
        fi

        fi

        if [ $three != 1 ]
        then
        echo "[ three != 1 ]"
        if [[ $4 != c* ]]
        then
            echo "$bv$3"
            #ICL
            if [ $1 == i ]
            then
                echo "workaround disable" #rm /c/git-source/client_sil_code-icl_prod/Intel/IceLakePlatSamplePkg/Features/Hsti/HstiIhvDxe/SecurePCHConfiguration.c #remove later ToDo
            fi
            ck "$bv$3"
        else
            #ICL
            if [ $1 == i ]
            then
                echo "workaround disable" #rm /c/git-source/client_sil_code-icl_prod/Intel/IceLakePlatSamplePkg/Features/Hsti/HstiIhvDxe/SecurePCHConfiguration.c #remove later ToDo
            fi
            ck $3
        fi

            cp -r $CB_Base/$CB_SI/Include/ConfigBlock $CB_Targ/$3/$CB_SI/Include/
            cp -r $CB_Base/$CB_SI/$CB_Amt/Include/ConfigBlock $CB_Targ/$3/$CB_SI/$CB_Amt/Include/
            cp -r $CB_Base/$CB_SI/Cpu/Include/ConfigBlock $CB_Targ/$3/$CB_SI/Cpu/Include/
        if [ $1 != t ]
        then
            cp -r $CB_Base/$CB_SI/$CB_Me/Include/ConfigBlock $CB_Targ/$3/$CB_SI/$CB_Me/Include/
        fi
            cp -r $CB_Base/$CB_SI/Pch/Include/ConfigBlock $CB_Targ/$3/$CB_SI/Pch/Include/
            cp -r $CB_Base/$CB_SI/SystemAgent/Include/ConfigBlock $CB_Targ/$3/$CB_SI/SystemAgent/Include/
        if [ $1 != c ]
        then
            cp -r $CB_Base/$CB_SI/Tbt/Include/ConfigBlock $CB_Targ/$3/$CB_SI/Tbt/Include/
        fi
            cp -r $CB_Base/$CB_SI/$CB_Amt/Library/DxeAmtPolicyLib/ $CB_Targ/$3/$CB_SI/$CB_Amt/Library/
            cp -r $CB_Base/$CB_SI/$CB_Amt/Library/PeiAmtPolicyLib/ $CB_Targ/$3/$CB_SI/$CB_Amt/Library/
            cp -r $CB_Base/$CB_SI/Cpu/Library/PeiCpuPolicyLib/ $CB_Targ/$3/$CB_SI/Cpu/Library/
            cp -r $CB_Base/$CB_SI/$CB_Me/Library/DxeMePolicyLib/ $CB_Targ/$3/$CB_SI/$CB_Me/Library/
            cp -r $CB_Base/$CB_SI/$CB_Me/Library/PeiMePolicyLib/ $CB_Targ/$3/$CB_SI/$CB_Me/Library/
            cp -r $CB_Base/$CB_SI/Pch/Library/DxePchPolicyLib/ $CB_Targ/$3/$CB_SI/Pch/Library/
            cp -r $CB_Base/$CB_SI/Pch/Library/PeiPchPolicyLib/ $CB_Targ/$3/$CB_SI/Pch/Library/
            cp -r $CB_Base/$CB_SI/SystemAgent/Library/DxeSAPolicyLib/ $CB_Targ/$3/$CB_SI/SystemAgent/Library/
            cp -r $CB_Base/$CB_SI/SystemAgent/Library/PeiSAPolicyLib/ $CB_Targ/$3/$CB_SI/SystemAgent/Library/
        if [ $1 != c ]
        then
            cp -r $CB_Base/$CB_SI/Tbt/Library/DxeITbtPolicyLib/ $CB_Targ/$3/$CB_SI/Tbt/Library/
            cp -r $CB_Base/$CB_SI/Tbt/Library/PeiITbtPolicyLib/ $CB_Targ/$3/$CB_SI/Tbt/Library/
        fi

        fi
    #
    # Below for debugging this function
    #
        #"$Merge_Base/Merge.exe" $CB_Targ/$2 $CB_Targ/$3

    }

    #
    # outputs changes from tag1 -> tag2 into CSV with commit and title columns
    # Usage: chg program tag1 tag2
    #
function chg() {
        if [[ $4 != c* ]]
        then
            echo "$bv$2".."$bv$3"
            git log "$bv$2".."$bv$3" --pretty=format:'%H,|||||%B|||||' | sed '/^Change-Id:/d' | sed '/^$/d' | sed '/^Original commit date:/d' | sed '/^Original commit hash:/d' | sed '/^Hsd-es-id:/d' | sed '/^Reviewed-by:/d' | sed '/^Tested-by:/d' | tr -d '\r' | tr -d '"' | sed 's/|||||/"/g' > $gitlogcsv/gitLogOutput__$1_$2--$3.csv
        else
            git log "$2".."$3" --pretty=format:'%H,|||||%B|||||' | sed '/^Change-Id:/d' | sed '/^$/d' | sed '/^Original commit date:/d' | sed '/^Original commit hash:/d' | sed '/^Hsd-es-id:/d' | sed '/^Reviewed-by:/d' | sed '/^Tested-by:/d' | tr -d '\r' | tr -d '"' | sed 's/|||||/"/g' > $gitlogcsv/gitLogOutput__$1_$2--$3.csv
        fi
    }

    #
    # using for external build from source
    #
function ext() {

    cp -R /c/git-source/ICL/Intel/IceLakePlatSamplePkg/Binaries/ /c/git-source/client_sil_code-ccg-cr-icl-intel/IceLakePlatSamplePkg/

    cp -R /c/git-source/ICL/Intel/CryptoPkg/ /c/git-source/client_sil_code-ccg-cr-icl-intel/

     cp -R /c/git-source/ICL/Intel/IceLakePlatSamplePkg/Tools/ToolScripts/ /c/git-source/client_sil_code-ccg-cr-icl-intel/IceLakePlatSamplePkg/Tools/

    mkdir /c/git-source/client_sil_code-ccg-cr-icl-intel/Conf
    cp /c/git-source/ICL/Conf/target.txt /c/git-source/client_sil_code-ccg-cr-icl-intel/Conf/target.txt
    cp /c/git-source/ICL/Edk2/BaseTools/Conf/build_rule.template /c/git-source/client_sil_code-ccg-cr-icl-intel/Conf/build_rule.txt
    cp /c/git-source/ICL/Conf/tools_def.txt  /c/git-source/client_sil_code-ccg-cr-icl-intel/Conf/tools_def.txt

    cp /c/git-source/ICL/Intel/IceLakeFspPkg/IceLakeFspPkgExtConfig.dsc /c/git-source/client_sil_code-ccg-cr-icl-intel/IceLakeFspPkg/IceLakeFspPkgExtConfig.dsc
    }


    #
    # outputs changes from tag1 -> tag2 into CSV with commit and title columns
    # Usage: chg program tag1 tag2
    #
function chg2() {

        if [[ $4 == c* ]]
        then
            echo "$2".."$3"
            git log "$2".."$3" --pretty=format:'START %s%n%H,|||||%B|||||%nEND' | sed '/^Change-Id:/d' | sed '/^$/d' | sed '/^Original commit date:/d' | sed '/^Original commit hash:/d' | sed '/^Hsd-es-id:/d' | sed '/^Reviewed-by:/d' | sed '/^Tested-by:/d' | tr -d '\r' | tr -d '"' | sed '/START \[TeamCity\]/,/END/d' | sed '/START Update MRC Release Notes/,/END/d' | sed 's/|||||/"/g' | sed '/^END/d'| sed '/^START/d'> $gitlogcsv/gitLogOutput__$1_$2--$3.csv
        else
        if [[ $4 != d* ]]
        then
            echo "$bv$2".."$bv$3"
            git log "$bv$2".."$bv$3" --pretty=format:'START %s%n%H,|||||%B|||||%nEND' | sed '/^Change-Id:/d' | sed '/^$/d' | sed '/^Original commit date:/d' | sed '/^Original commit hash:/d' | sed '/^Hsd-es-id:/d' | sed '/^Reviewed-by:/d' | sed '/^Tested-by:/d' | tr -d '\r' | tr -d '"' | sed '/START \[TeamCity\]/,/END/d' | sed '/START Update MRC Release Notes/,/END/d' | sed 's/|||||/"/g' | sed '/^END/d'| sed '/^START/d'> $gitlogcsv/gitLogOutput__$1_$2--$3.csv
        else
            echo "$bv$2".."$bv$3"
            git log "$bv$2".."$bv$3" --pretty=format:'START %s%n%H,|||||%B|||||%nEND' $5 | sed '/^Change-Id:/d' | sed '/^$/d' | sed '/^Original commit date:/d' | sed '/^Original commit hash:/d' | sed '/^Hsd-es-id:/d' | sed '/^Reviewed-by:/d' | sed '/^Tested-by:/d' | tr -d '\r' | tr -d '"' | sed '/START \[TeamCity\]/,/END/d' | sed '/START Update MRC Release Notes/,/END/d' | sed 's/|||||/"/g' | sed '/^END/d'| sed '/^START/d'> $gitlogcsv/gitLogOutput__$1_$2--$3.csv
        fi
        fi
}    

    #
    # shortcut for generating log for ROW code review optimizations work
    #
function prettylog() {
        #git log "$1".."$2" --name-only --pretty=format:'==========================START=================================================%nCommit: %H%nAuthor: %an %ae%nDate:  %cd%n--------------------------------------------------------------------------------%nIP Tags:%n%n%B%n--------------------------------------------------------------------------------%n[Changed Files]' ./IceLakeSiliconPkg ./IceLakePlatSamplePkg | sed '/^Test-Verified:/d' | sed '/^Reviewed-on:/d' | sed '/^Attestation-link:/d' | sed '/^Signed-off-by:/d' | sed '/^Original commit date:/d' | sed '/^Hsd-es-id:/d' | sed '/^Reviewed-by:/d' | sed '/^Tested-by:/d' | tr -d '\r' | tr -d '"' > ../../ICL_review_scripts/text.log
    git log "$1".."$2" --pretty=format:"================================================================================ %nCommit: %H %nAuthor: %cn <%ce> %nDate: %cd %n-------------------------------------------------------------------------------- %n%B%n-------------------------------------------------------------------------------- %n[Changed Files]" --name-only
    }

    #
    # Opens last apple release notes in notepad and word //todo make it open in word
    #
function lastrelease() {
        export dir_ret=$PWD

        if [ $1 == t ]
        then
            cd "$relnotesbase/TGL"
        fi
        if [ $1 == i ]
        then
            cd "$relnotesbase/ICL"
        fi
        if [ $1 == c ]
        then
            cd "$relnotesbase/CFLCNL"
        fi
        if [ $1 == cm ]
        then
            cd "$relnotesbase/CML"
        fi
        if [ $1 == a ]
        then
            cd "$relnotesbase/AML"
        fi

        export dir=$PWD
        unset -v latest

          if [ "$OS_TYPE" == WIN ]
          then
        for file in "$dir"/*; do
          [[ $file -nt $latest ]] && latest=$file
        done
          else
            export file=$(ls -tp | grep -v /$ | head -1)
          fi

        if [ "$OS_TYPE" == MAC ]
        then
            Open -a $markdowntool $file
        else
        start $file
        fi
        textedit $file
        cd $dir_ret
    }

    #
    # Used for Apple release notes process
    # gets delta between 2 tags and creates release notes file along with opening diff and .csv in excel for review
    #
function release() {
        export dir_ret=$PWD
        echo $dir_ret
        if [ $1 == t ]
        then
            cd "$relnotesbase/TGL"
        fi
        if [ $1 == i ]
        then
            cd "$relnotesbase/ICL"
        fi
        if [ $1 == c ]
        then
            cd "$relnotesbase/CFLCNL"
        fi
        if [ $1 == cm ]
        then
            cd "$relnotesbase/CML"
        fi
        if [ $1 == a ]
        then
            cd "$relnotesbase/AML"
        fi

        export dir=$PWD
        unset -v latest
          if [ "$OS_TYPE" == WIN ]
          then
            for file in "$dir"/*; do
              [[ $file -nt $latest ]] && latest=$file
            done
            echo $file
            echo $3${file:4}
            export fn=$(basename $file)
            export dn=$(dirname $file)
          else
            export file=$(ls -tp | grep -v /$ | head -1)
            echo $file
            echo $3${file:4}
            export fn=$(basename $file)
		export dn=$PWD        
          fi #end [ "$OS_TYPE" == WIN ]   
        
        if [ $1 == c ]
        then
            export nn=${fn:4}
        else
            export nn=${fn:5}
        fi

        if [[ $nn == *"."*"."* ]]; then
            echo $nn
            export nn=${nn:2}
            echo $nn
        fi

        cp $file $dn/v$3$nn
        cd $dir_ret

        #chg $1 $2 $3 old function does not remove automatically all the teamcity and mrc autocheckins
        chg2 "$1" $2 $3
        CB $1 $2 $3 

    if [ "$OS_TYPE" == WIN ]
    then
        
        markdowntool "$dn/v$3$nn" &
        difftool $CB_Targ/$2 $CB_Targ/$3 &
        spreadsheettool "$base/GitLogReleases/gitLogOutput__$1_$2--$3.csv"
        textedit $dn/v$3$nn &
    else
        Open -a $markdowntool $dn/v$3$nn &
        difftool $CB_Targ/$2 $CB_Targ/$3 &
        spreadsheettool $gitlogcsv/gitLogOutput__$1_$2--$3.csv
        textedit $dn/v$3$nn &
    fi #end [ "$OS_TYPE" == WIN ]
    }

    #
    # Setup directory structure on new machine
    #
    #
    # Add main git source directory here along with any other non-standard locations
    #
    #    base
    #     |-CB_Check
    #     |-Ext_Check
    #     |-GitLogReleases
    #     |-client_sil_code-ccg-bios-release-tool
    #     |-logs
    #     |-patches
    #     |-crtools
    #     |-IniFiles
    #     |-Plugins
    #     |-Git_Release_Notes

function setupdirs() {
    #    if [ ! -d $base/CB_Check ]
    #    then
    #        mkdir $base/CB_Check
    #    fi
        if [ ! -d $base/Ext_Check ]
        then
            mkdir $base/Ext_Check
        fi
    #    if [ ! -d $base/GitLogReleases ]
    #    then
    #        mkdir $base/GitLogReleases
    #    fi
    #    if [ ! -d $base/Git_Release_Notes ]
    #    then
    #        mkdir $base/Git_Release_Notes
    #    fi
        if [ ! -d $base/staginglogs ]
        then
            mkdir $base/staginglogs
        fi
	if [ ! -d $base/logs ]
	then
		mkdir $base/logs
	fi
        if [ ! -d $base/patches ]
        then
            mkdir $base/patches
        fi
        if [ ! -d $base/Plugins ]
        then
            cp -r $base/client_sil_code-ccg-bios-release-tool/Tools/GitExport/Plugins/ $base/Plugins/
        fi
        if [ ! -d $base/IniFiles ]
        then
            cp -r $base/client_sil_code-ccg-bios-release-tool/Tools/GitExport/Inis/ $base/IniFiles/
        fi
        if [ ! -d $base/crtools ]
        then
            GH
            edkrepo clone ./crtools CrTools
        fi
        if [ ! -f $crtools/xpg-tools/GitExport/gitexport_Plugin_Arch.py ]
        then
            cp $base/client_sil_code-ccg-bios-release-tool/Tools/GitExport/gitexport_Plugin_Arch.py $crtools/xpg-tools/GitExport/gitexport_Plugin_Arch.py
        fi
        if [ ! -f $bashhome/bash_helper_config.xml ]
        then
            cp $base/client_sil_code-ccg-bios-release-tool/Tools/BashHelper/bash_helper_config.xml $bashhome/bash_helper_config.xml
        fi
    }

    #
    # helper function to call gitexport without having to enter a bunch of text
    # Usage gitexport program commitstart commitend (Optional) b for base export type
    #
function gitexport() {
        #do things with parameters like $1 such as
        GE
        date
        if [ "$4" == p ]
        then
            export Gexport="gitexport_Plugin_Arch.py"
        else
            export Gexport="gitexport.py"
        fi

        if [ "$5" == b ]
        then
            export extype="B"
        else
            export extype="S"
        fi

    if [ "$OS_TYPE" == WIN ]
    then
        if [ $1 == t ]
        then
            /c/python36/python.exe $Gexport -c $inihome/IniFiles/ClientIntelRepoTGL.ini -l export_log.text -q -$extype $2 -E $3
            #/c/python36/python.exe gitexport.py -c $inihome/IniFiles/ClientIntelRepoTGL.ini -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == i ]
        then
            /c/python36/python.exe $Gexport -c $inihome/IniFiles/ClientIntelRepoICL.ini -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == c ]
        then
            /c/python36/python.exe $Gexport -c $inihome/IniFiles/ClientIntelRepoCNL.ini -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == a ]
        then
            /c/python36/python.exe $Gexport -c $inihome/IniFiles/ClientIntelRepoKBL.ini -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == cm ]
        then
            /c/python36/python.exe $Gexport -c $inihome/IniFiles/ClientIntelRepo_CMLA.ini -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == crow ]
        then
            /c/python36/python.exe $Gexport -c $inihome/IniFiles/ClientIntelRepo_CFL.ini -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == irow ]
        then
            /c/python36/python.exe $Gexport -c $inihome/IniFiles/ClientIntelRepo_ICL.ini -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == cmrow ]
        then
            /c/python36/python.exe $Gexport -c $inihome/IniFiles/ClientIntelRepo_CML.ini -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == trow ]
        then
            /c/python36/python.exe $Gexport -c $inihome/IniFiles/ClientIntelRepo_TGL.ini -l export_log.text -q -s /c/git-source/C1S/Intel -t /c/git-source/client_sil_code-ccg-cr-tgl-intel -$extype $2 -E $3
        fi
        if [ $1 == tsic ]
        then
            /c/python36/python.exe $Gexport -c $inihome/IniFiles/ClientIntelRepo_TGL_SIC.ini -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == plug ]
        then
            /c/python36/python.exe gitexport_Plugin_Arch.py -c $inihome/IniFiles/$5 -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == edk2 ]
        then
            /c/python36/python.exe $Gexport -c $inihome/IniFiles/ClientEdkRepo.ini -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == edkp ]
        then
            /c/python36/python.exe $Gexport -c $crtools/xpg-tools/GitExport/DcgEdk2PlatformsRepo.ini -l export_log.text -q -s /c/git-source/Edk2Platforms_IAFW/Edk2Platforms -t  /c/git-source/CCG-Generic-EDK2Platforms -$extype $2 -E $3
        fi
        if [ $1 == test ]
        then
            /c/python36/python.exe $Gexport -c $inihome/IniFiles/ClientIntelRepo_test.ini -l export_log.text -q -$extype $2 -E $3
        fi
    else
        if [ $1 == t ]
        then
            python gitexport.py -c '/Users/$my_idsid/git-source/src/IniFiles/Mac Copies/ClientIntelRepoTGL.ini' -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == i ]
        then
            python gitexport.py -c '/Users/$my_idsid/git-source/src/IniFiles/Mac Copies/ClientIntelRepoICL.ini' -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == c ]
        then
            python gitexport.py -c '/Users/$my_idsid/git-source/src/IniFiles/Mac Copies/ClientIntelRepoCNL.ini' -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == a ]
        then
            python gitexport.py -c '/Users/$my_idsid/git-source/src/IniFiles/Mac Copies/ClientIntelRepoKBL.ini' -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == crow ]
        then
            python gitexport.py -c '/Users/$my_idsid/git-source/src/IniFiles/Mac Copies/ClientIntel_ReleaseRepo.ini' -l export_log.text -q -$extype $2 -E $3
        fi
        if [ $1 == nvs ]
        then
            python gitexport_plugin.py -c '/Users/$my_idsid/git-source/src/IniFiles/Mac Copies/ClientIntelRepoTGL_NVS.ini' -l export_log.text -q -$extype $2 -E $3
        fi
    fi #end [ "$OS_TYPE" == WIN ]
    date
    } 
