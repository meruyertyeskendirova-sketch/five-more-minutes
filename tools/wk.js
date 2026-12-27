// Невидимое окно с движком Safari (WebKit): osascript -l JavaScript tools/wk.js АДРЕС СЕКУНДЫ ШИРИНА ВЫСОТА ФАЙЛ_ОТВЕТА [имя браузера]
// Нужен hl.py с ключом --safari: на iPhone все браузеры работают на этом же движке.
ObjC.import('Cocoa'); ObjC.import('WebKit');
function run(a) {
  const W = +a[2], H = +a[3], app = $.NSApplication.sharedApplication; app.setActivationPolicy(1);
  const win = $.NSWindow.alloc.initWithContentRectStyleMaskBackingDefer($.NSMakeRect(20, 20, W, H), 0, 2, false); win.setAlphaValue(.01); win.setIgnoresMouseEvents(true);
  const cfg = $.WKWebViewConfiguration.alloc.init; cfg.setWebsiteDataStore($.WKWebsiteDataStore.nonPersistentDataStore); cfg.setMediaTypesRequiringUserActionForPlayback(0);
  const web = $.WKWebView.alloc.initWithFrameConfiguration($.NSMakeRect(0, 0, W, H), cfg); try { web._setWindowOcclusionDetectionEnabled(false); } catch (e) { } // иначе WebKit считает прозрачное окно закрытым и не рисует кадры
  if (a[5]) web.setCustomUserAgent(a[5]);
  try { web._setPageMuted(1); } catch (e) { } // без звука
  win.setContentView(web); win.orderFrontRegardless;
  web.loadRequest($.NSURLRequest.requestWithURL($.NSURL.URLWithString(a[0])));
  const end = Date.now() + a[1] * 1000, fm = $.NSFileManager.defaultManager;
  while (Date.now() < end && !fm.fileExistsAtPath(a[4])) $.NSRunLoop.currentRunLoop.runModeBeforeDate($.NSDefaultRunLoopMode, $.NSDate.dateWithTimeIntervalSinceNow(.05));
}
