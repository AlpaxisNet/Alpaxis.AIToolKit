# Installs the skills of this kit for assistants that read a skills folder, such as Codex (~/.agents/skills).
# Usage:   python install_skills.py            run it again after an update of the kit or when you move its folder
#          python install_skills.py --remove
# Claude Code does not need this: it installs the kit as a plugin. Needs only Python.
import argparse
import re
import shutil
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
MARK = ".alpaxis-kit"
PLACE = re.compile(r"The kit is the folder two levels above this skill's folder")


def main():
    cli = argparse.ArgumentParser(description="Install the skills of the Alpaxis kit.", allow_abbrev=False)
    cli.add_argument("--folder", default="~/.agents/skills", help="the skills folder of the assistant (default: %(default)s)")
    cli.add_argument("--remove", action="store_true", help="take the skills away again")
    args = cli.parse_args()
    target, done = Path(args.folder).expanduser().resolve(), []
    if target == KIT / "skills":
        sys.exit("this is the skills folder of the kit itself")
    skills = sorted((KIT / "skills").glob("*/SKILL.md"))
    taken = [s.parent.name for s in skills if (target / s.parent.name).exists() and not (target / s.parent.name / MARK).is_file()]
    if taken:
        sys.exit(f"{target} already has skills with these names that are not from this kit: {', '.join(taken)}. Nothing was changed.")
    for skill in skills:
        folder = target / skill.parent.name
        if folder.exists():
            shutil.rmtree(folder)
        if not args.remove:
            text, count = PLACE.subn(lambda _: f"The kit is the folder `{KIT.as_posix()}`", skill.read_text("utf-8"))
            if count != 1:
                sys.exit(f"{skill}: the line that says where the kit is was not found")
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text(text, "utf-8")
            (folder / MARK).write_text(KIT.as_posix() + "\n", "utf-8")
        done.append(skill.parent.name)
    print(f"{'removed from' if args.remove else 'installed in'} {target}: {', '.join(done)}")
    if not args.remove:
        print("Start the assistant again. The skills use the documentation and tools in this folder, so do not delete it.")


if __name__ == "__main__":
    main()
