import contextlib
import json
import urllib.request as urllib

try:
    import sublime
except ImportError:
    from test.stubs import sublime

from gist_20_exceptions import MissingCredentialsException, SimpleHTTPError


def token_auth_string():
    settings = sublime.load_settings('Gist.sublime-settings')
    token = settings.get('token')

    if not token:
        raise MissingCredentialsException()

    return token


def api_request(url, data=None, token=None, https_proxy=None, method=None):
    """TODO: Implement this function"""
    # Get token if not provided
    if not token:
        token = token_auth_string()
    
    # Set up headers
    headers = {
        'Authorization': 'Bearer {}'.format(token),
        'Content-Type': 'application/json'
    }
    
    # Prepare the data - encode to bytes for urllib
    if data is not None:
        data = json.dumps(data).encode('utf-8')
    
    # Determine the HTTP method if not specified
    if method is None:
        method = 'POST' if data is not None else 'GET'
    
    # Create the request
    req = urllib.Request(url, data=data, headers=headers, method=method)
    
    # Set up proxy handler if proxy is provided
    if https_proxy:
        proxy_handler = urllib.ProxyHandler({'https': https_proxy})
        opener = urllib.build_opener(proxy_handler)
    else:
        opener = urllib.build_opener()
    
    # Make the request
    try:
        response = opener.open(req)
        response_data = response.read().decode('utf-8')
        return json.loads(response_data)
    except urllib.HTTPError as e:
        error_message = e.read().decode('utf-8')
        raise SimpleHTTPError(e.code, error_message)
