import os
import re

try:
    import sublime
except ImportError:
    from test.stubs import sublime


def gistify_view(view, gist, gist_filename):
    statusline_string = "Gist: " + gist_title(gist)[0]

    if not view.file_name():
        view.set_name(gist_filename)
    elif os.path.basename(view.file_name()) != gist_filename:
        statusline_string = "%s (%s)" % (statusline_string, gist_filename)

    view.settings().set('gist_html_url', gist["html_url"])
    view.settings().set('gist_description', gist['description'])
    view.settings().set('gist_url', gist["url"])
    view.settings().set('gist_filename', gist_filename)
    view.set_status("Gist", statusline_string)


def ungistify_view(view):
    view.settings().erase('gist_html_url')
    view.settings().erase('gist_description')
    view.settings().erase('gist_url')
    view.settings().erase('gist_filename')
    view.erase_status("Gist")


def gist_title(gist):
    settings = sublime.load_settings('Gist.sublime-settings')
    description = gist.get('description')

    if description and settings.get('prefer_filename') is False:
        title = description
    else:
        title = list(gist['files'].keys())[0]

    if settings.get('show_authors'):
        return [title, gist.get('owner').get('login')]

    return [title]


def gists_filter(all_gists, name_prefix=''):
    settings = sublime.load_settings('Gist.sublime-settings')
    prefix = settings.get('gist_prefix')
    if prefix:
        prefix_len = len(prefix)

    if settings.get('gist_tag'):
        tag_prog = re.compile(
            r'(^|\s)#' + re.escape(settings.get('gist_tag')) + r'($|\s)'
        )
    else:
        tag_prog = False

    gists = []
    gists_names = []

    for gist in all_gists:
        name = gist_title(gist)

        if not gist['files']:
            continue

        if prefix:
            if name[0][0:prefix_len] == prefix:
                name[0] = name[0][prefix_len:]  # remove prefix from name
            else:
                continue  # pragma: no cover (CPython's peephole optimizer replace it with jump to the top of the loop)

        if tag_prog:
            match = re.search(tag_prog, name[0])

            if match:
                name[0] = name[0][0 : match.start()] + name[0][match.end() :]
            else:
                continue  # pragma: no cover (CPython's peephole optimizer replace it with jump to the top of the loop)

        name[0] = name_prefix + name[0]  # add name_prefix to name

        gists.append(gist)
        gists_names.append(name)

    return [gists, gists_names]


def set_syntax(view, file_data):
    """Set the syntax for the view based on file data."""
    # Get the filename from file_data
    if isinstance(file_data, dict):
        filename = file_data.get('filename', '')
    else:
        filename = file_data

    if not filename:
        return

    # Map file extensions to Sublime Text syntax files
    syntax_map = {
        '.py': 'Python/Python.sublime-syntax',
        '.js': 'JavaScript/JavaScript.sublime-syntax',
        '.ts': 'TypeScript/TypeScript.sublime-syntax',
        '.html': 'HTML/HTML.sublime-syntax',
        '.css': 'CSS/CSS.sublime-syntax',
        '.json': 'JSON/JSON.sublime-syntax',
        '.xml': 'XML/XML.sublime-syntax',
        '.yaml': 'YAML/YAML.sublime-syntax',
        '.yml': 'YAML/YAML.sublime-syntax',
        '.md': 'Markdown/Markdown.sublime-syntax',
        '.rb': 'Ruby/Ruby.sublime-syntax',
        '.php': 'PHP/PHP.sublime-syntax',
        '.java': 'Java/Java.sublime-syntax',
        '.c': 'C/C++.sublime-syntax',
        '.cpp': 'C/C++.sublime-syntax',
        '.h': 'C/C++.sublime-syntax',
        '.go': 'Go/Go.sublime-syntax',
        '.rs': 'Rust/Rust.sublime-syntax',
        '.sh': 'ShellScript/Shell-Unix-Generic.sublime-syntax',
        '.bash': 'ShellScript/Shell-Unix-Generic.sublime-syntax',
        '.sql': 'SQL/SQL.sublime-syntax',
        '.scala': 'Scala/Scala.sublime-syntax',
        '.swift': 'Swift/Swift.sublime-syntax',
        '.kt': 'Kotlin/Kotlin.sublime-syntax',
        '.lua': 'Lua/Lua.sublime-syntax',
        '.pl': 'Perl/Perl.sublime-syntax',
        '.r': 'R/R.sublime-syntax',
        '.tex': 'LaTeX/LaTeX.sublime-syntax',
        '.groovy': 'Groovy/Groovy.sublime-syntax',
        '.gradle': 'Groovy/Groovy.sublime-syntax',
    }

    # Get the file extension
    _, ext = os.path.splitext(filename)
    ext = ext.lower()

    # Set the syntax if we have a mapping
    if ext in syntax_map:
        view.set_syntax_file(syntax_map[ext])
