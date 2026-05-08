allowlist = ['python', 'pip', 'pytest', 'node', 'npm', 'npx', 'git', 'ls', 'dir', 'cat', 'type', 'echo', 'where', 'which', 'find', 'xargs', 'head', 'tail', 'more', 'less', 'code', 'code-insiders', 'echo']
denylist = ['rm', 'del', 'rmdir', 'mv', 'rename', 'cp', 'copy', 'chmod', 'chown', 'chgrp', 'ln', 'mklink', 'mount', 'umount', 'dd', 'format', 'diskpart', 'parted', 'fdisk', 'sfdisk', 'shutdown']

def is_command_allowed(tokens: list[str]) -> bool:
    if not tokens:
        return False
    command = tokens[0].lower()
    if command in denylist:
        return False
    if command in allowlist:
        return True
    # For commands not explicitly listed, we can choose to deny by default
    return False