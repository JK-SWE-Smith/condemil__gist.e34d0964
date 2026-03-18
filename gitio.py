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
    data = urlencode({"url": req_url}).encode()

    try:
        with contextlib.closing(urlopen(gitio_url, data)) as response:
            body = response.read().decode()
            if response.status == 200:
                return None, "https://git.io/{}".format(req_url)

            return body, None
    except HTTPError as e:
        with contextlib.closing(e):
            return e.read().decode(), None
    except URLError:
        return "Gist: Error contacting git.io", None


class GitioCommand(sublime_plugin.TextCommand):
    def run(self, edit):
        self.view.window().show_input_panel(caption, "", self.on_done, None, None)

    def on_done(self, req_url):
        """TODO: Implement this function"""
        error, short_url = gitio(req_url)
        if error:
            sublime.error_message(error)
        else:
            # Insert the shortened URL at the current cursor position
            for region in self.view.sel():
                if region.empty():
                    self.view.insert(self.edit, region.begin(), short_url)
                else:
                    self.view.replace(self.edit, region, short_url)
