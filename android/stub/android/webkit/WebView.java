package android.webkit;

/**
 * Только для сборки: внутри Android Studio лежит урезанный WebView, в нём нет половины методов.
 * Здесь одни заголовки, в приложение этот файл не попадает: на телефоне работает настоящий WebView.
 */
public class WebView extends android.widget.AbsoluteLayout {
    public WebView(android.content.Context c) { super(c); }
    public static void setWebContentsDebuggingEnabled(boolean on) { }
    public WebSettings getSettings() { return null; }
    public void setWebViewClient(WebViewClient c) { }
    public void loadUrl(String url) { }
    public void evaluateJavascript(String js, ValueCallback<String> done) { }
    public void onPause() { }
    public void onResume() { }
    public void destroy() { }
}
