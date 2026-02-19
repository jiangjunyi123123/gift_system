package com.gift.system;

import android.os.Bundle;
import android.webkit.WebSettings;
import android.webkit.WebView;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        
        // 获取 WebView 并配置允许混合内容
        WebView webView = getBridge().getWebView();
        if (webView != null) {
            WebSettings settings = webView.getSettings();
            // 允许混合内容（HTTP 和 HTTPS）
            settings.setMixedContentMode(WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);
            // 允许从任意来源加载
            settings.setAllowFileAccess(true);
            settings.setAllowContentAccess(true);
            // 允许加载图片
            settings.setLoadsImagesAutomatically(true);
            settings.setBlockNetworkImage(false);
            // 启用 DOM 存储
            settings.setDomStorageEnabled(true);
            // 允许 JavaScript
            settings.setJavaScriptEnabled(true);
        }
    }
}
