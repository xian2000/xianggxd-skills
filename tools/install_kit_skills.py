"""Install this kit's own skills, preserving local edits unless explicitly forced."""
import install_skills


def main(argv=None):
    return install_skills.main(argv, own_only=True)


if __name__ == "__main__":
    raise SystemExit(main())
