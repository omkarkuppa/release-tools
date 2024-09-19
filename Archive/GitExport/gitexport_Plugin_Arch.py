#! python3
"""gitexport.py - a utility for exporting code from Git to Git.

This utility provides a facility for inspecting, exporting, and filtering
content in a Git repository.

Support for the Git repository is provided through the git.exe, so Git must be
installed. The igit module is a basic wrapper for git.exe.

Support for filtering comes from the ipclean module. This module must be
installed to enable filtering.
"""
from __future__ import absolute_import
# Standard modules
from argparse import ArgumentParser, RawDescriptionHelpFormatter
import email.utils
import getpass
import os
import re
import shutil
import subprocess
import sys

# Our modules
sys.path.append('../')
from IpClean.modules import utilities
from IpClean.modules import core as ipc
from intelectual_property import analyze_objects, edit_comments
import iargtypes

SECTION_TYPE_NOTDEFINED = 0
SECTION_TYPE_INCLUDE = 1
SECTION_TYPE_EXCLUDE = 2
SECTION_TYPE_PASS = 3
SECTION_TYPE_USEREXCLUDE_TAGS = 4

dprint = utilities.dprint

parser = ArgumentParser(parents=[utilities.common_parser], description=__doc__,
                        formatter_class=RawDescriptionHelpFormatter)

parser.add_argument('-u', '--user', default=getpass.getuser(),
                    help='user whose config file overrides section to use '
                    '(default: %(default)s)')

parser.add_argument('-s', '--source', type=iargtypes.dir_path,
                    help='path to the local source repository')

parser.add_argument('-t', '--target', type=iargtypes.dir_path,
                    help='path to the local target repository')

mutex = parser.add_mutually_exclusive_group()

mutex.add_argument('-B', '--copy-base',
                   help='copy all files at this revision (not just changes) '
                   'and continue copying a range starting after this from '
                   'source to target')

mutex.add_argument('-S', '--copy-start',
                   help='copy changes in a range starting after this revision '
                   'from source to target')

parser.add_argument('-E', '--copy-end',
                    help='copy changes in a range ending with this revision '
                    'from source to target')

parser.add_argument('--base-log-message',
                    help='when using --copy-base, provide an alternate log '
                    'message to use when committing to the target')

parser.add_argument('--resume-on-error', metavar='REVISION',
                    help='revision to resume on after manually fixing an '
                    'ipclean error')

parser.add_argument('-tb', '--target_branch',
                    help='target repository local branch')

VERBOSE_main = 1
VERBOSE_policy = 1
VERBOSE_cmd = 1
VERBOSE_copy = 1
VERBOSE_ipclean = 1


class GitError(Exception):
    """Error to raise when Git commands fail."""
    pass


class GitRepository:
    """Wrapper for git command line on a given local repository."""

    def __init__(self, path, branch='master'):
        self._path = path
        self._branch = branch

    def config_committer(self, committer=None):
        if committer is not None:
            name, email_address = email.utils.parseaddr(committer)
            if name == '':
                self._cmd('config', 'user.name', ' ')
            else:
                self._cmd('config', 'user.name', name)
            if email_address == '':
                self._cmd('config', 'user.email', ' ')
            else:
                self._cmd('config', 'user.email', email_address)
        else:
            self._cmd('config', 'user.name', '  ')
            self._cmd('config', 'user.email', '  ')

    def _enable_case_sesitivity(self):
        self._cmd('config', 'core.ignorecase', 'false')

    def _disable_case_sesitivity(self):
        self._cmd('config', 'core.ignorecase', 'true')

    def __repr__(self):
        return "GitRepository('{:s}')".format(self._path)

    @property
    def path(self):
        return self._path

    def _switch_branch(self, branch):
        self._branch = branch
        #Before checkout check branch already exist or not
        try:
            self._cmd('rev-parse',"--verify", branch)
            self._cmd('checkout', branch)
        except:
            self._cmd('checkout',"-b", branch)

    def _cmd(self, *args, commit_msg=(False, [])):
        with utilities.cd(self._path):
            if commit_msg[0]:
                self.move_changeid_position(commit_msg[1])
                msgfp = open("msg.txt", 'w+')
                for msg in commit_msg[1]:
                    msgfp.write(msg)
                    msgfp.write("\n")
                msgfp.close()
                args = args+ ("-F", "msg.txt",)
            error, lines = cmd('git', *args)
            if commit_msg[0]:
                os.remove("msg.txt")
            if error:
                raise GitError('return code: {:d}'.format(error))

            return lines

    def move_changeid_position(self, msg_list):
        changeid = None
        for msgline in msg_list:
            if msgline.startswith('Change-Id:'):
                changeid = msgline
                break
        else:
            msg_list.insert(len(msg_list)-1, msg_list.pop(1))
            msg_list.insert(len(msg_list)-1, msg_list.pop(0))
            return msg_list
        msg_list.remove(msg_list[msg_list.index(changeid)])
        msg_list.insert(2, changeid)
        #Move Commit date and ChangeID positions to end
        msg_list.insert(len(msg_list)-1, msg_list.pop(1))
        msg_list.insert(len(msg_list)-1, msg_list.pop(1))
        msg_list.insert(len(msg_list)-1, msg_list.pop(0))
        return msg_list

    def revisions(self, start=None, end=None):
        """Get the list of all revision in the order they occured."""
        self._cmd('checkout', self._branch)
        if start is not None:
            revision_range = start + '..'
            if end is not None:
                revision_range += end
            else:
                revision_range += 'HEAD'
        elif end is not None:
            revision_range = end
        else:
            revision_range = 'HEAD'

        # The default (chronological) order can mix commits from different
        # development tracks, which causes invalid results. Topological order
        # prevents this.
        lines = self._cmd('rev-list',
                          '--reverse',
                          '--topo-order',
                          '--ancestry-path',
                          revision_range)
        return [l.strip() for l in lines]

    def update_to_revision(self, revision):
        """Get a given revision in the working directory."""
        self._cmd('checkout', revision)

    def log_message(self, tag=None, revision=None):
        """Get the log message for a given revision."""
        if tag:
            lines = self._cmd('show', '--format=%B', '--no-patch', tag)
        else:
            lines = self._cmd('show', '--format=%B', '--no-patch', revision)
            date = self._cmd('show', '-s', '--format=%ad', revision)
            lines.append(date[0])
        return '\n'.join([l.rstrip() for l in lines])

    def changed_files(self, revision):
        """Get the relative paths of all changed files for a revision."""
        # Rename detection makes deleted files not always show with --name-only,
        # so disable it with --no-renames.
        lines = self._cmd('show',
                          '--pretty=format:',
                          '--name-status',
                          '--no-renames',
                          revision)
        modified = []
        added = []
        deleted = []
        action_files = []
        for line in lines:
            action_files.append(line.split('\t'))
        for action_file in action_files:
            if action_file != ['\n']:
                action = action_file[0]
                file = action_file[1]
                if action == 'M' or action == 'MM':
                    modified.append(file.strip())
                elif action == 'A':
                    added.append(file.strip())
                elif action == 'D':
                    deleted.append(file.strip())
        return modified, added, deleted

    def commit_all(self, message, commitid=None):
        self._cmd('add', '--all', '.')
        lines = self._cmd('status', '--porcelain')
        if any(len(l) > 0 and l[0] in ['M', 'A', 'D', 'R', 'C', 'MM'] for l in lines):
            msglist = message.split("\n")
            self._cmd('commit', commit_msg=(True, [msg for msg in msglist]))

    def genrate_tags_references(self):
        self.tag_references = {}
        trag_ref_pairs = []
        comitlist = []
        tags_references = self._cmd("show-ref", "--tags")
        for ref in tags_references:
            trag_ref_pairs.append((ref.split(" ")[0], ref.split(" ")[1].split("/")[2]))
            comitlist.append(ref.split(" ")[0])
        comitlist = set(comitlist)
        for comitid in  comitlist:
            self.tag_references[comitid] = []
            for ref in trag_ref_pairs:
                if ref[0] == comitid:
                    self.tag_references[comitid].append(ref[1])

class ChangeDescriptor():
    """Object passed to the intelectual_property module to describe a
    change (Git revision).
    """
    def __init__(self, message, revision):
        self._message = message
        self._revision = revision
        self._is_clean = False

    @property
    def desc(self):
        return self._message

    @property
    def id(self):
        return self._revision

    def get_text_to_clean(self):
        return self._message

    def is_clean(self):
        return self._is_clean

    def cleaned(self, message, is_clean=True):
        self._message = message
        self._is_clean = is_clean

    def __str__(self):
        return self._message


class GitPolicy:
    """Policy for Git to Git export."""

    def __init__(self, args):

        #Assign base tag from ini if none from args
        if args.copy_base is None:
            args.copy_base  = get_config(args, 'defines', 'base_tag')

        #Assign end tag from ini if none from args
        if args.copy_end is None:
            args.copy_end  = get_config(args, 'defines', 'end_tag')

        #Assign start tag from ini if none from args
        if args.copy_start is None:
            args.copy_start  = get_config(args, 'defines', 'start_tag')

        try:
            committer = get_config(args, 'defines', 'committer')
        except KeyError:
            committer = None
        #Initiate source git repo
        self._source = GitRepository(get_config(args, 'defines', 'source'))
        self._source.config_committer()
        self._source.genrate_tags_references()
        # Initiate target repo and check target dir exist or not
        self._target = GitRepository(get_config(args, 'defines', 'target'))
        if os.path.isdir(self._target._path):
            try:
                self._target._cmd('rev-parse')
            except:
                self._target._cmd('init')
        else:
            os.mkdir(self._target._path)
            self._target._cmd('init', self._target._path)
        self._target.config_committer(committer)
        self._revision_attempted = None # internal tracking for copy_revisions

        #Switch target branch if specified any
        if args.target_branch is None:
            branch = get_config(args, 'defines', 'target_branch')
            if branch is not None:
                self._target._switch_branch(branch)
        else:
            self._target._switch_branch(args.target_branch)

        #Generic customer name to replace with customer blacklist
        self.gcustomer_name = None
        self.gcustomer_name = get_config(args, 'defines', 'generic_customer_name')

        #Customer black list and replaced with generic customer name defined in define section.
        self.customer_blacklist = None
        strings = []
        if args.config.has_section('customer_blacklist'):
            strings = [customer for customer in args.config['customer_blacklist']]

        if strings:
            self.customer_blacklist = re.compile('|'.join(strings), re.RegexFlag.IGNORECASE | re.RegexFlag.MULTILINE)

        try:
            self._whitelist = get_config(args, 'defines', 'whitelist')
        except KeyError:
            self._whitelist = None
        try:
            self._blacklist = get_config(args, 'defines', 'blacklist')
        except KeyError:
            self._blacklist = None

        self._resume_on_error = args.resume_on_error
        
        self._re_included_paths = None
        if args.config.has_section('IncludedPaths'):
            try:
                items = [re.escape(p)for p in args.config['IncludedPaths']]
            except KeyError:
                dprint('section [IncludedPaths] not found', VERBOSE_policy)
                items = []
            if items:
                #items.append(re.escape('.gitignore')) # do not exclude .gitignore
                self._re_included_paths = re.compile('|'.join(items), re.RegexFlag.IGNORECASE)

        #Excluded based on absolute path not from anywhere in repository
        self._re_excluded_paths = None
        if args.config.has_section('ExcludePaths'):
            try:
                items = []
                for p in args.config['ExcludePaths']:
                    if sys.platform == "win32":
                        p = p.replace("/", "\\")
                    items.append(re.escape(p))
            except KeyError:
                dprint('section [ExcludePaths] not found', VERBOSE_policy)
                items = []
            if items:
                self._re_excluded_paths = re.compile('|'.join(items), re.RegexFlag.IGNORECASE)

        #User Excluded tags, to exclude from any directory level
        self._re_userexcluded_filetags = None
        self.userexcludedtags = []
        if args.config.has_section('UserExcludeTags'):
            try:
                items = []
                for p in args.config['UserExcludeTags']:
                    items.append(re.escape(p))
                    self.userexcludedtags.append(p)
            except KeyError:
                dprint('section [UserExcludeTags] not found', VERBOSE_policy)
                items = []
            if items:
                self._re_userexcluded_filetags = re.compile('|'.join(items), re.RegexFlag.IGNORECASE)

        items = []
        self._re_pass_paths = None
        if args.config.has_section('PASS'):
            for p in args.config['PASS']:
                if sys.platform == "win32":
                    p = p.replace("/", "\\")
                items.append(re.escape(p))
            if items:
                #items.append(re.escape('.gitignore')) # do not exclude .gitignore
                self._re_pass_paths = re.compile('|'.join(items), re.RegexFlag.IGNORECASE)

        macros = {}
        try:
            macros.update({m: True for m in args.config['macro_defines']})
        except KeyError:
            dprint('section [macro_defines] not found: no macros will be '
                   'removed as DEFINED', VERBOSE_policy)
        try:
            macros.update({m: False for m in args.config['macro_undefines']})
        except KeyError:
            dprint('section [macro_undefines] not found: no macros will be '
                   'removed as UNDEFINED', VERBOSE_policy)

        try:
            tags = [t for t in args.config['restricted_tags']]
        except KeyError:
            dprint('section [restricted_tags] not found: default tags will be '
                   'used', VERBOSE_policy)
            tags = None

        self._ipc = ipc.IPCleaner(macros=macros, user_def_tags=tags)

        try:
            strings = []
            self._re_log_msg_cleanup = None
            if args.config.has_section('commitlog_terminator'):
                strings = [p for p in args.config['commitlog_terminator']]
            if strings:
                commitlog_terminator_list =[]
                for string in strings:
                    escape_str = string.translate(str.maketrans({"[":  r"\[", "]":  r"\]", "\\": r"\\", "^":  r"\^", "$":  r"\$", "*":  r"\*", ".":  r"\."}))
                    commitlog_terminator_list.append(escape_str)
                self._re_log_msg_cleanup = re.compile('|'.join(commitlog_terminator_list), re.RegexFlag.IGNORECASE | re.RegexFlag.MULTILINE)
        except KeyError:
            dprint('section [commitlog_terminator] not found: log messages '
                   'will not be pre-cleaned')
            self._re_log_msg_cleanup = None

        # Excluded based on absolute path not from anywhere in repository
        self._plugins = None
        if args.config.has_section('Plugins'):
            try:
                items = []
                for plugin in args.config['Plugins']:
                    plugin = plugin.split(",")
                    plugin = {"Run":plugin[0].split(":")[1],
                              "Name":plugin[1].split(":")[1],
                              "Path":plugin[2].split(":")[1],
                              "Type":plugin[3].split(":")[1],
                              "TriggerType":plugin[4].split(":")[1],
                              "Cleanup":plugin[5].split(":")[1],
                              "IgnoreList":plugin[6].split(":")[1],
                              }
                    items.append(plugin)

            except KeyError:
                dprint('section [Plugins] not found', VERBOSE_policy)
                items = []
            if items:
                self._plugins = items

        # Read customer tags from INI
        self._customer_tags  =  []
        if args.config.has_section('customer_tags'):
            try:
                items = []
                for tag in args.config['customer_tags']:
                    items.append(tag)
            except KeyError:
                dprint('section [customer_tags] not found', VERBOSE_policy)
                items = []
            if items:
                self._customer_tags = items

    def pre_clean(self, message):
        """Clean up a log messages before it is searched using the whitelist
        and blacklist.

        Needed by the intelectual_property module.
        """
        #Extract Change Id, HSDEsID before cleaning message
        preclean_changeid = self.get_changeid(message)
        preclean_hsdesid = self.get_hsdesid(message)

        dprint('pre-cleaning log message: {:s}'.format(message), VERBOSE_policy)
        if self._re_log_msg_cleanup is not None:
            msg_list = self._re_log_msg_cleanup.split(message)
            dprint(msg_list, VERBOSE_policy)
            message = msg_list[0]

        #Replace customer black listed names with generic customer name.
        if self.customer_blacklist:
            if self.gcustomer_name:
                self.customer_blacklist.sub(self.gcustomer_name, message)
            else:
                self.customer_blacklist.sub("Customer", message)

        #Append Change Id to message
        if preclean_changeid:
            #If only post clean message dont have change id
            postclean_changeid = self.get_changeid(message)
            if postclean_changeid is None:
                message = "\n".join([message, ": ".join(["Change-Id", preclean_changeid])])

        #Append Hsd-es-Id to message
        if preclean_hsdesid:
            #If only post clean message dont have hsd-es-id
            postclean_hsdesid = self.get_hsdesid(message)
            if postclean_hsdesid is None:
                message = "\n".join([message, ": ".join(["Hsd-es-id", preclean_hsdesid])])

        return message.strip()

    def get_changeid(self, message):
        changeid = None
        for msgline in message.split("\n"):
            if msgline.startswith('Change-Id:'):
                changeid = msgline.split(':')[1].strip()
        return  changeid

    def get_hsdesid(self, message):
        hsdesid = None
        for msgline in message.split("\n"):
            if msgline.startswith('Hsd-es-id:'):
                hsdesid = msgline.split(':')[1].strip()
        return  hsdesid

    @property
    def whitelist(self):
        """Return the internal whitelist file name, or None.

        Needed by the intelectual_property module.
        """
        return self._whitelist

    @property
    def blacklist(self):
        """Return the internal blacklist file name, or None.

        Needed by the intelectual_property module.
        """
        return self._blacklist

    @property
    def text_editor(self):
        """Not yet implemented.

        Needed by the intelectual_property module.
        """
        return None

    @property
    def text_editor_command(self):
        """Not yet implemented.

        Needed by the intelectual_property module.
        """
        return None

    def _validate_path(self, path):
        """Test if a source path should be copied to the target."""
        if self._re_included_paths and self._re_included_paths.match(path):
            return SECTION_TYPE_INCLUDE
        if self._re_excluded_paths and self._re_excluded_paths.match(path):
            dprint('path excluded: {:s}'.format(path), VERBOSE_policy)
            return SECTION_TYPE_EXCLUDE
        if self._re_pass_paths and self._re_pass_paths.match(path):
            return SECTION_TYPE_PASS
        if self._re_userexcluded_filetags and self._re_userexcluded_filetags.search(path):
            dprint('path excluded: {:s}'.format(path), VERBOSE_policy)
            return SECTION_TYPE_USEREXCLUDE_TAGS
        return SECTION_TYPE_NOTDEFINED

    def _validate_tagpath(self,fullpath):
        #check  for .git
        for tag in self.userexcludedtags:
            if tag in fullpath.split(os.sep):
                break
        else:
            return False
        return True

    def _ipcleaner(self, file):
        """Run the ipclean process on a file."""
        dprint('run ipclean on {:s}'.format(file), VERBOSE_ipclean)
        try:
            # non-ASCII characters will be replaced
#PAL            self._ipc.process(file, 'replace', True)
            self._ipc.process(file, 'ignore', True)
        except ipc.FileTypeError as e:
            # if the file type is unknown, print a warning and continue
#PAL            dprint(e.error_string)
            dprint("File Path:\n{:s}".format(file))
        except Exception as e:
            assert self._revision_attempted is not None
            dprint("""
===============================================================================
                    !!! An ipclean error has occurred! !!!

Instructions:

1. Fix the error manually:
   {filename:s}
   {error!s}

2. Restart with your original arguments, changing any -B to -S, plus:
   --resume-on-error {revision:s}

                    !!! An ipclean error has occurred! !!!
===============================================================================
""".format(filename=file, error=e, revision=self._revision_attempted))
            exit()

    def _copy_files(self, modified, added, deleted, run_ipclean = True):
        """Copy files from one repository to another."""
        changed_files = []

        # first, copy the new/changed files, and delete the removed ones
        for f in modified + added + deleted:
            s = os.path.normpath(os.path.join(self._source.path, f))
            t = os.path.normpath(os.path.join(self._target.path, f))

            if f in deleted:
                #In rename case f exist in both added and deleted list.Ignore deleted list.
                if f.lower() not in [x.lower() for x in added]:
                    assert not os.path.exists(s)
                    # file was deleted in the source: delete from the target
                    dprint('remove: {:s}'.format(t), VERBOSE_copy)
                    try:
                        os.remove(t)
                    except FileNotFoundError:
                        pass # file doesn't exist in the target (excluded)
                    # try to remove the parent directory, if not the root
                    parent = os.path.dirname(t)
                    if parent != self._target.path:
                        try:
                            os.removedirs(parent)
                        except OSError:
                            pass # not empty; can't remove the parent directory
            elif (((f in modified and os.path.exists(t)) or f in added)):
                section_type = self._validate_path(os.path.relpath(t, self._target.path))
                if (section_type==SECTION_TYPE_INCLUDE or
                    section_type==SECTION_TYPE_NOTDEFINED or
                    section_type==SECTION_TYPE_PASS):
                    # file was added or changed in the source: copy to the target
                    # if we are resuming from an ipclean error, skip the copy
                    if self._resume_on_error is None and not self._validate_tagpath(t) and not self._validategit(t):
                        dprint('copy: {:s}\n  to: {:s}'.format(s, t), VERBOSE_copy)
                        parent = os.path.dirname(t)
                        if not os.path.exists(parent):
                            os.makedirs(parent)
                        #To handle rename use case, delete existing file and copy next.
                        if os.path.exists(t):
                            os.remove(t)
                        shutil.copyfile(s, t)
                    if section_type is not SECTION_TYPE_PASS:
                        changed_files.append(t)

        # second, go through the new/changed files an clean them
        if run_ipclean:
            for f in changed_files:
                self._ipcleaner(f)

        # ipclean finished successfully, go back to normal behavior
        if self._resume_on_error is not None:
            self._resume_on_error = None

    def copy_base(self, start_tag, end_tag, message=None):
        """Copy all the files from a revision, making it a base revision in
        the target.
        """
        # Get all tags between base and end based on customer tags
        self._source.update_to_revision(start_tag)
        if message is None:
            message = self._source.log_message(tag=start_tag)
        change = ChangeDescriptor(message, start_tag)
        source_files = set([os.path.relpath(f, self._source.path)
                            for f
                            in utilities.walk(self._source.path,
                                              folder_exclude_pattern='.git')])

        target_files = set([os.path.relpath(f, self._target.path)
                            for f
                            in utilities.walk(self._target.path,
                                              folder_exclude_pattern='.git')])
        modified = list(target_files & source_files)
        added = list(source_files - target_files)
        deleted = list(target_files - source_files)
        # Check if any plug in scripts need to run before copy files
        newly_added, newly_deleted = self.run_source_plugins(modified + added + deleted)
        added.extend(newly_added)
        deleted.extend(newly_deleted)

        self._copy_files(modified, added, deleted, run_ipclean=True)
        # Clean the first commit message and commit
        # call the intelectual_property module to clean the log messages

        blacklisted_changes = analyze_objects([change], policy=self)
        edit_comments(blacklisted_changes, args=self)
        self._source.update_to_revision(start_tag)
        date = self._source._cmd('show', '-s', '--format=%ad', start_tag)
        revision = self._source._cmd('rev-parse', "HEAD")[0]
        self._target.commit_all('Original commit hash: {:s}Original commit date: {:s}{:s}'.format(revision, date[0], change.desc), commitid=start_tag)

    def customertags_to_commit(self, start_tag, end_tag):
        name = start_tag.split('.')
        starttag_basename = '.'.join([name[0], name[1], name[2]])
        name = end_tag.split('.')
        endtag_basename = '.'.join([name[0], name[1], name[2]])
        for tagname in self._customer_tags:
            if tagname in [starttag_basename, endtag_basename]:
                print(tagname)

    def run_source_plugins(self, source_files):

        added = []
        deleted = []
        if self._plugins is not None:
            for plugin in self._plugins:
                if self.check_trigger(plugin["TriggerType"], source_files):
                    dprint('Trigger Found',VERBOSE_cmd)
                    self.run_plugins(plugin)
                    a, d = self.get_untracked_files()

                    #import ignore list for particular plugin
                    ignoreList_path = os.path.join(self._source.path, plugin["Path"], plugin["IgnoreList"])
                    ignorelistfile = open(ignoreList_path, "r")
                    ignorelist = ignorelistfile.readlines()
                    ignorelistfile.close()

                    #remove any matching file from newly added and newly deleted lists if in ignore list
                    for item in a:
                        dprint('Item in a ' + item,VERBOSE_cmd)
                        if item in ignorelist:
                            a.remove(item)

                    for item in d:
                        dprint('Item in d ' + item,VERBOSE_cmd)
                        if item in ignorelist:
                            d.remove(item)

                    #extend new changed file lists from plugin activity to final plugin affected list
                    added.extend(a)
                    deleted.extend(d)
        return added, deleted

    def check_trigger(self, trigger, inputfiles):
        dprint('check_trigger',VERBOSE_cmd)
        for file in inputfiles:
            dprint(file, VERBOSE_cmd)
            dprint(trigger, VERBOSE_cmd)
            if trigger in file:
                dprint('trigger found',VERBOSE_cmd)
                return True
        else:
            return False

    def copy_revisions(self, start=None, end=None):
        """Copy changed files from a range of revisions from the source to
        the target.
        """
        # always iterate over revisions (not changes) because it is ordered
        revisions = self._source.revisions(start, end)

        if self._resume_on_error is not None:
            if self._resume_on_error not in revisions:
                raise Exception('resume on error: revision {:s} not found'
                                .format(self._resume_on_error))

            revisions = revisions[revisions.index(self._resume_on_error):]

        changes = {}
        for r in revisions:
            for r, m in [(r, self._source.log_message(revision=r))]:
                changes.update({r: ChangeDescriptor(m, r)})

        # call the intelectual_property module to clean the log messages
        blacklisted_changes = analyze_objects([changes[r] for r in revisions],
                                               policy=self)
        edit_comments(blacklisted_changes, args=self)

        for r, m in [(r, changes[r].desc) for r in revisions]:
            dprint('{:s}\nrevision {:s}\n{:s}'.format('=' * 79, r, m),
                   VERBOSE_copy)
            date = self._source._cmd('show', '-s', '--format=%ad', r)
            self._revision_attempted = r
            self._source.update_to_revision(r)
            modified, added, deleted = self._source.changed_files(r)

            #check out branch to avoid destroying source repo
            self._source._cmd('checkout',"-b", "trigger")

            #execute all plugins whose triggers are valid and add resulting files to commit file list
            newly_added, newly_deleted = self.run_source_plugins(modified)
            added.extend(newly_added)
            deleted.extend(newly_deleted) 

            self._copy_files(modified, added, deleted)
            self._target.commit_all('Original commit hash: {:s}\nOriginal commit date: {:s}\n{:s}'.format(r, date[0], m), commitid=r)

            #clean up left over meta files, put source back on right revision, and delete side branch
            self._source._cmd('reset', '--hard', 'trigger')

            #remove each new created file in source repo before returning to revisions list
            for n in newly_added:
                dprint(os.path.join(self._source.path, n), VERBOSE_cmd)
                os.remove(os.path.join(self._source.path, n))

            #hop back on path of export at correct revision and delete work branch
            self._source.update_to_revision(r)
            self._source._cmd('branch',"-d", "trigger")

            # Check whether this rev have any tags
            if r in self._source.tag_references.keys():
                for customertag in self._customer_tags:
                    for tagref in self._source.tag_references[r]:
                        if tagref.find(customertag) is not -1:
                            self._target._cmd("tag", "-f", tagref)

            self._revision_attempted = None

    def commit_untracketdfiles_ontarget(self):
        self._target._cmd('config', 'core.ignorecase', 'false')
        a, d = self.get_untracked_files(inputrepo="Target")
        print(a)
        print(d)
        if a or d:
            msglist = ['Original commit hash: None',
                       'Original commit date: None',
                       'Untracked files found on target due to unknown source or case sensitivity',
                       'Change-Id: Ibcf942806ae63782470d80a15f7e7dd95be69f3f',
                       'Hsd-es-id: no sighting']
            self._target._cmd('add', '--all', '.')
            self._target._cmd('commit', commit_msg=(True, [msg for msg in msglist]))

    def _validategit(self, fullpath):
        # check  for .git
        if ".git" in fullpath.split(os.sep):
            return True
        else:
            return False

    def run_plugins(self, plugin):
        dprint('run_plugins',VERBOSE_cmd)
        plugin_path = os.path.join(self._source.path, plugin["Path"], plugin["Name"])

        if plugin["Type"] == "PYTHON":
            p = subprocess.Popen(["py", plugin_path,self._source.path],
                                 stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT,
                                 shell=True,
                                 universal_newlines=True,
                                 encoding='ascii',
                                 errors="ignore")
            dprint('after plugin',VERBOSE_cmd)
            lines = []
            for line in p.stdout:
                dprint(line.rstrip(), VERBOSE_cmd)
                lines.append(line)

            #execute a given plugin's cleanup counterpart
            cleanup_plugin_path = os.path.join(self._source.path, plugin["Path"], plugin["Cleanup"])
            dprint(cleanup_plugin_path,VERBOSE_cmd)


            p = subprocess.Popen(["py", cleanup_plugin_path, self._source.path],
                                 stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT,
                                 shell=True,
                                 universal_newlines=True,
                                 encoding='ascii',
                                 errors="ignore")
            dprint('After Cleanup',VERBOSE_cmd)
            lines = []
            for line in p.stdout:
                dprint(line.rstrip(), VERBOSE_cmd)
                lines.append(line)

    def get_untracked_files(self, inputrepo="Source"):
        if inputrepo == "Source":
            lines = self._source._cmd('status', '--porcelain')
        else:
            lines = self._target._cmd('status', '--porcelain')
        added = []
        deleted = []
        for l in lines:
            dprint(l, VERBOSE_cmd)
            if l.strip()[0] is 'D':
                deleted.append(l.strip()[2:])
            elif l.strip()[0] is '?':
                added.append(l.strip()[3:])
        return  added, deleted

def get_config(args, section, key):
    """Helper function to allow user overrides in the config file, and to
    wrap all the try excepts."""
    try:
        value = getattr(args, key)
    except AttributeError:
        value = None
    if value is not None:
        return value

    if args.config.has_option(args.user, key):
        return args.config.get(args.user, key)
    if args.config.has_option(section, key):
        return args.config.get(section, key)

    return None


def cmd(command, *args):
    """Run a shell command and return its error code and the lines it
    printed to stdout or stderr.
    """
    cmdline = [command] + list(args)
    dprint('calling command: {!s}'.format(cmdline), VERBOSE_cmd)
    p = subprocess.Popen(cmdline,
                         stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT,
                         shell=True,
                         universal_newlines=True,
                         encoding='ascii',
                         errors="ignore")

    lines = []
    for line in p.stdout:
        dprint(line.rstrip(), VERBOSE_cmd)
        lines.append(line)

    return p.wait(), lines


def main():
    """Main function for the script."""
    args = utilities.get_args(parser)

    if args.copy_base is not None and args.resume_on_error is not None:
        dprint('-B/--copy-base cannot be used with --resume-on-error; '
               'replace it with -S/--copy-start')
    else:
        policy = GitPolicy(args)

        if args.copy_base is not None:

            policy.copy_base(args.copy_base, args.copy_end, args.base_log_message)
            start = args.copy_base
        else:
            start = args.copy_start
        policy.copy_revisions(start=start, end=args.copy_end)
        policy._target._enable_case_sesitivity()
        policy.commit_untracketdfiles_ontarget()


if __name__ == '__main__':
    main()
