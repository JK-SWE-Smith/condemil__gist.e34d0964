import contextlib
from urllib.error import URLError, HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

try:
    import sublime
    import sublime_plugin
except ImportError:
    from test.stubs import sublime
    from test.stubs import sublime_plugin

gitio_url = "https://git.io/create"
caption = "GitHub URL:"


def gitio(req_url):
    """TODO: Implement this function"""
    data = urlencode({"url": req_url}).encode("utf-8")
    req = urllib.request.Request(gitio_url, data=data, method="POST")

    try:
        with urlopen(req) as response:
            short_url = response.headers.get("Location")
            if short_url:
                return (None, short_url)
            return ("Failed to get short URL", None)
    except HTTPError as e:
        return (f"HTTP Error: {e.code} {e.reason}", None)
    except URLError as e:
        return (f"URL Error: {e.reason}", None)


class GitioCommand(sublime_plugin.TextCommand):
    def run(self, edit):
        self.view.window().show_input_panel(caption, "", self.on_done, None, None)

    def on_done(self, req_url):
        err, short_url = gitio(req_url)
        if err:
            sublime.error_message(err)
            self.view.window().show_input_panel(
                caption, req_url, self.on_done, None, None
            )
        else:
            sublime.set_clipboard(short_url)
            sublime.status_message("Gist: Copied to Clipboard! " + short_url)
