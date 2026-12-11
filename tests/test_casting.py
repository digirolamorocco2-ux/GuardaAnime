from pathlib import Path

def test_tv_casting_controls_are_present_and_guarded():
    html = Path('public/index.html').read_text(encoding='utf-8')
    assert 'cast_sender.js?loadCastFramework=1' in html
    assert 'DEFAULT_MEDIA_RECEIVER_APP_ID' in html
    assert 'requestSession()' in html
    assert 'session.loadMedia(request)' in html
    assert 'webkitShowPlaybackTargetPicker' in html
    assert 'video.remote?.prompt' in html
    assert 'url.protocol!==\'https:\'' in html
    assert 'data-video="directVideo"' in html
    assert 'data-video="hybridVideo"' in html
    assert 'File locale' in html or 'file locale' in html
    assert 'youtube-nocookie.com/embed/' in html  # iframe embed remains separate; no false cast claim
