package com.paperland.trails;

import android.os.Build;
import android.os.Bundle;
import android.view.InputDevice;
import android.view.MotionEvent;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import com.getcapacitor.BridgeActivity;

/* Dec 31 f: a WebView has no pointer lock, so the app itself catches the mouse while a gun is aimed (Android pointer capture)
   and hands the bare movement, buttons and wheel to the game, which asks for them once a frame (window.PLWMouse.poll()). */
public class MainActivity extends BridgeActivity {
    private final Object lock = new Object();
    private final StringBuilder ev = new StringBuilder();
    private float dx, dy, wheel, px, py, moved;
    private int btn, fingers;
    private long downAt;
    private boolean cap, want;
    private WebView web;

    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        web = getBridge().getWebView();
        web.addJavascriptInterface(new Mouse(), "PLWMouse");
        if (Build.VERSION.SDK_INT >= 26) web.setOnCapturedPointerListener((v, e) -> { captured(e); return true; });
    }

    @Override
    public void onPointerCaptureChanged(boolean has) {
        super.onPointerCaptureChanged(has);
        boolean drop;
        synchronized (lock) { cap = has; drop = has && !want; }
        if (drop && Build.VERSION.SDK_INT >= 26) web.releasePointerCapture();
    }

    private void buttons(int now) {
        int[] bit = { MotionEvent.BUTTON_PRIMARY, MotionEvent.BUTTON_SECONDARY };
        for (int i = 0; i < 2; i++) {
            boolean a = (btn & bit[i]) != 0, b = (now & bit[i]) != 0;
            if (a != b && ev.length() < 200) ev.append(b ? 'd' : 'u').append(i == 0 ? '0' : '2');
        }
        btn = now;
    }

    private void captured(MotionEvent e) {
        int act = e.getActionMasked();
        synchronized (lock) {
            if (act == MotionEvent.ACTION_SCROLL) { wheel += e.getAxisValue(MotionEvent.AXIS_VSCROLL); return; }
            if (e.isFromSource(InputDevice.SOURCE_TOUCHPAD)) { pad(e, act); return; }
            if (act == MotionEvent.ACTION_MOVE || act == MotionEvent.ACTION_HOVER_MOVE) {
                for (int i = 0; i < e.getHistorySize(); i++) { dx += e.getHistoricalX(i); dy += e.getHistoricalY(i); }
                dx += e.getX(); dy += e.getY();
            }
            buttons(e.getButtonState());
        }
    }

    /* a trackpad reports where the fingers are: one finger moves, two scroll, a tap clicks (two fingers: right) */
    private void pad(MotionEvent e, int act) {
        InputDevice d = e.getDevice();
        InputDevice.MotionRange r = d == null ? null : d.getMotionRange(MotionEvent.AXIS_X, e.getSource());
        float k = r != null && r.getRange() > 1 ? 900f / r.getRange() : 1f, x = e.getX(0), y = e.getY(0);
        if (act == MotionEvent.ACTION_DOWN) { downAt = e.getEventTime(); fingers = 1; moved = 0; }
        else if (act == MotionEvent.ACTION_POINTER_DOWN) fingers = Math.max(fingers, e.getPointerCount());
        else if (act == MotionEvent.ACTION_MOVE) {
            float mx = (x - px) * k, my = (y - py) * k;
            moved += Math.abs(mx) + Math.abs(my);
            if (e.getPointerCount() == 1) { dx += mx; dy += my; } else wheel += my / 60f;
        } else if (act == MotionEvent.ACTION_UP && moved < 14 && e.getEventTime() - downAt < 230 && btn == 0) ev.append(fingers > 1 ? "d2u2" : "d0u0");
        px = x; py = y;
        if (act == MotionEvent.ACTION_POINTER_UP && e.getActionIndex() == 0 && e.getPointerCount() > 1) { px = e.getX(1); py = e.getY(1); }
        buttons(e.getButtonState());
    }

    private class Mouse {
        /* b: the buttons held right now, as the page counts them (1 left, 2 right) */
        @JavascriptInterface
        public boolean grab(int b) {
            if (Build.VERSION.SDK_INT < 26) return false;
            synchronized (lock) { want = true; dx = dy = wheel = 0; ev.setLength(0); btn = b & 3; }
            runOnUiThread(() -> { if (!web.hasFocus()) web.requestFocus(); web.requestPointerCapture(); });
            return true;
        }

        @JavascriptInterface
        public void drop() {
            synchronized (lock) { want = false; }
            runOnUiThread(() -> { if (Build.VERSION.SDK_INT >= 26) web.releasePointerCapture(); });
        }

        @JavascriptInterface
        public String poll() {
            synchronized (lock) {
                String s = (cap ? "1" : "0") + ";" + dx + ";" + dy + ";" + wheel + ";" + ev;
                dx = dy = wheel = 0; ev.setLength(0);
                return s;
            }
        }
    }
}
