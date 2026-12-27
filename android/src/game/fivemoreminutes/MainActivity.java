package game.fivemoreminutes;

import android.app.Activity;
import android.content.pm.ApplicationInfo;
import android.content.res.AssetManager;
import android.graphics.Color;
import android.graphics.Rect;
import android.media.AudioManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.DisplayCutout;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ValueCallback;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.TextView;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.Collections;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

/**
 * «Ещё пять минут» для Android. Вся игра лежит внутри приложения (assets/www), экран целиком занимает WebView.
 * Файлы игра просит по адресу appassets.androidplatform.net: Google держит его как раз для файлов из приложения,
 * настоящего сайта за ним нет, запросы перехватываются здесь и в сеть не уходят.
 */
public class MainActivity extends Activity {
    private static final String HOST = "appassets.androidplatform.net";
    private static final String START = "https://" + HOST + "/index.html?app";

    private FrameLayout root;
    private WebView web;
    private int cutL, cutT, cutR, cutB;
    private long lostAt = -1000000;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        setVolumeControlStream(AudioManager.STREAM_MUSIC);
        if (Build.VERSION.SDK_INT >= 28) { // картинка заходит под вырез камеры, кнопки от него отодвигает сама игра
            WindowManager.LayoutParams a = w.getAttributes();
            a.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            w.setAttributes(a);
        }
        root = new FrameLayout(this);
        root.setBackgroundColor(Color.BLACK);
        setContentView(root);
        fill();
        open();
    }

    private void open() {
        try {
            web = new WebView(this);
        } catch (RuntimeException e) { // WebView выключен или как раз обновляется
            web = null;
            say("Телефону нужен «Android System WebView».\nУстанови или включи его в Google Play и открой игру снова.");
            return;
        }
        WebView.setWebContentsDebuggingEnabled((getApplicationInfo().flags & ApplicationInfo.FLAG_DEBUGGABLE) != 0);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true); // здесь лежат сохранения
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setTextZoom(100);
        s.setSupportZoom(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        web.setBackgroundColor(Color.BLACK);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setVerticalScrollBarEnabled(false);
        web.setHorizontalScrollBarEnabled(false);
        web.setHapticFeedbackEnabled(false);
        web.setOnLongClickListener(new View.OnLongClickListener() { // долгое касание — это «держать кнопку», а не выделение текста
            @Override
            public boolean onLongClick(View v) {
                return true;
            }
        });
        web.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
            @Override
            public WindowInsets onApplyWindowInsets(View v, WindowInsets in) {
                if (Build.VERSION.SDK_INT >= 28) {
                    DisplayCutout c = in.getDisplayCutout();
                    float d = getResources().getDisplayMetrics().density;
                    cutL = c == null ? 0 : Math.round(c.getSafeInsetLeft() / d);
                    cutT = c == null ? 0 : Math.round(c.getSafeInsetTop() / d);
                    cutR = c == null ? 0 : Math.round(c.getSafeInsetRight() / d);
                    cutB = c == null ? 0 : Math.round(c.getSafeInsetBottom() / d);
                    tellCutout();
                }
                return v.onApplyWindowInsets(in);
            }
        });
        if (Build.VERSION.SDK_INT >= 29) web.addOnLayoutChangeListener(new View.OnLayoutChangeListener() {
            @Override
            public void onLayoutChange(View v, int l, int t, int r, int b, int ol, int ot, int or, int ob) {
                // джойстик у самого края экрана не должен срабатывать как системный жест «назад»
                v.setSystemGestureExclusionRects(Collections.singletonList(new Rect(0, 0, r - l, b - t)));
            }
        });
        web.setWebViewClient(new Client());
        root.addView(web, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        web.requestFocus();
        web.loadUrl(START);
    }

    /** Полный экран без панелей; они выезжают на пару секунд, если провести от края. */
    @SuppressWarnings("deprecation")
    private void fill() {
        Window w = getWindow();
        if (Build.VERSION.SDK_INT >= 30) {
            w.setDecorFitsSystemWindows(false);
            WindowInsetsController c = w.getInsetsController();
            if (c != null) {
                c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                c.hide(WindowInsets.Type.systemBars());
            }
        } else {
            w.getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                    | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                    | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        }
    }

    private void js(String code) {
        if (web != null) web.evaluateJavascript(code, null);
    }

    private void tellCutout() {
        js("window.gameInsets&&gameInsets(" + cutL + "," + cutT + "," + cutR + "," + cutB + ")");
    }

    private void say(String text) {
        TextView v = new TextView(this);
        v.setText(text);
        v.setTextColor(0xffffd9a0);
        v.setTextSize(18);
        v.setGravity(Gravity.CENTER);
        v.setPadding(80, 40, 80, 40);
        root.removeAllViews();
        root.addView(v, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
    }

    @Override
    public void onWindowFocusChanged(boolean on) {
        super.onWindowFocusChanged(on);
        if (on) fill();
    }

    @Override
    protected void onPause() {
        js("window.gameSleep&&gameSleep(true)"); // пауза и тишина
        if (web != null) web.onPause();
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        fill();
        if (web != null) web.onResume();
        js("window.gameSleep&&gameSleep(false)");
    }

    @Override
    protected void onDestroy() {
        if (web != null) {
            root.removeView(web);
            web.destroy();
            web = null;
        }
        super.onDestroy();
    }

    /** «Назад»: в игре — пауза, в меню — шаг назад, из главного меню — выход. Решает сама игра (gameBack в src/main.js). */
    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        if (web == null) {
            finish();
            return;
        }
        web.evaluateJavascript("window.gameBack?gameBack():false", new ValueCallback<String>() {
            @Override
            public void onReceiveValue(String v) {
                if (!"true".equals(v)) finish();
            }
        });
    }

    private final class Client extends WebViewClient {
        @Override
        public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
            return file(r.getUrl());
        }

        @Override
        public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
            return !HOST.equals(r.getUrl().getHost()); // уходить со своей страницы некуда
        }

        @Override
        public void onPageFinished(WebView v, String url) {
            tellCutout();
        }

        /** Система отобрала у игры память. Сохранение цело, поэтому просто открываем заново; второй раз подряд — объясняем. */
        @Override
        public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
            if (v != web) return true;
            root.removeView(web);
            web.destroy();
            web = null;
            long now = SystemClock.elapsedRealtime();
            boolean again = now - lostAt < 60000;
            lostAt = now;
            if (again) say("Телефону не хватает памяти.\nЗакрой другие приложения и открой игру снова: сохранение цело.");
            else open();
            return true;
        }
    }

    private WebResourceResponse file(Uri u) {
        String scheme = u.getScheme();
        if (!"https".equals(scheme) && !"http".equals(scheme)) return null; // картинки data: рисует сам WebView
        Map<String, String> head = new HashMap<>();
        head.put("Cache-Control", "no-cache");
        if (HOST.equals(u.getHost())) try {
            String p = u.getPath();
            if (p == null || p.length() < 2) p = "/index.html";
            InputStream in = getAssets().open("www" + p, AssetManager.ACCESS_STREAMING);
            String type = type(p);
            return new WebResourceResponse(type, type.startsWith("text/") || type.endsWith("json") ? "utf-8" : null, 200, "OK", head, in);
        } catch (IOException e) {
            // такого файла в игре нет: ниже ответ 404
        }
        return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", head, new ByteArrayInputStream(new byte[0]));
    }

    private static String type(String p) {
        switch (p.substring(p.lastIndexOf('.') + 1).toLowerCase(Locale.ROOT)) {
            case "html": return "text/html";
            case "js": return "text/javascript"; // с другим типом модули не запустятся
            case "css": return "text/css";
            case "json": return "application/json";
            case "webmanifest": return "application/manifest+json";
            case "png": return "image/png";
            case "jpg": return "image/jpeg";
            case "webp": return "image/webp";
            case "svg": return "image/svg+xml";
            case "woff2": return "font/woff2";
            case "mp3": return "audio/mpeg";
            case "glb": return "model/gltf-binary";
            default: return "application/octet-stream";
        }
    }
}
