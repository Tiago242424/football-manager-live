# Shared by the Playwright suites: every fixed wait_for_timeout is followed by a condition wait until no CSS transition is
# still running (the left rail and room transitions take ~550ms), so slow or busy machines do not race the UI.
from playwright.async_api import Page
_orig = Page.wait_for_timeout
_JS = "()=>!document.getAnimations().some(a=>a.constructor.name==='CSSTransition'&&a.playState==='running')"
async def _settled(self, ms):
    await _orig(self, ms)
    try: await self.wait_for_function(_JS, timeout=5000)
    except Exception: pass
Page.wait_for_timeout = _settled
