.class public Lcom/zad/app/MainActivity;
.super Landroid/app/Activity;
.implements Lcom/zad/app/Sink;

.field private web:Landroid/webkit/WebView;

.field public sr:Landroid/speech/SpeechRecognizer;

.method public constructor <init>()V
    .registers 1
    invoke-direct {p0}, Landroid/app/Activity;-><init>()V
    return-void
.end method

.method protected onCreate(Landroid/os/Bundle;)V
    .registers 6
    invoke-super {p0, p1}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V
    invoke-virtual {p0}, Lcom/zad/app/MainActivity;->getWindow()Landroid/view/Window;
    move-result-object v0
    const v1, -0xf0b3c6
    invoke-virtual {v0, v1}, Landroid/view/Window;->setStatusBarColor(I)V
    new-instance v0, Landroid/webkit/WebView;
    invoke-direct {v0, p0}, Landroid/webkit/WebView;-><init>(Landroid/content/Context;)V
    iput-object v0, p0, Lcom/zad/app/MainActivity;->web:Landroid/webkit/WebView;
    invoke-virtual {v0}, Landroid/webkit/WebView;->getSettings()Landroid/webkit/WebSettings;
    move-result-object v1
    const/4 v2, 0x1
    invoke-virtual {v1, v2}, Landroid/webkit/WebSettings;->setJavaScriptEnabled(Z)V
    invoke-virtual {v1, v2}, Landroid/webkit/WebSettings;->setDomStorageEnabled(Z)V
    invoke-virtual {v1, v2}, Landroid/webkit/WebSettings;->setGeolocationEnabled(Z)V
    const/4 v3, 0x0
    invoke-virtual {v1, v3}, Landroid/webkit/WebSettings;->setMediaPlaybackRequiresUserGesture(Z)V
    new-instance v1, Lcom/zad/app/Client;
    invoke-direct {v1, p0}, Lcom/zad/app/Client;-><init>(Landroid/app/Activity;)V
    invoke-virtual {v0, v1}, Landroid/webkit/WebView;->setWebViewClient(Landroid/webkit/WebViewClient;)V
    new-instance v1, Lcom/zad/app/Chrome;
    invoke-direct {v1}, Lcom/zad/app/Chrome;-><init>()V
    invoke-virtual {v0, v1}, Landroid/webkit/WebView;->setWebChromeClient(Landroid/webkit/WebChromeClient;)V
    new-instance v1, Lcom/zad/app/Bridge;
    invoke-direct {v1, p0}, Lcom/zad/app/Bridge;-><init>(Lcom/zad/app/MainActivity;)V
    const-string v2, "ZadApp"
    invoke-virtual {v0, v1, v2}, Landroid/webkit/WebView;->addJavascriptInterface(Ljava/lang/Object;Ljava/lang/String;)V
    invoke-static {p0}, Lcom/zad/app/Adhan;->startUrl(Landroid/app/Activity;)Ljava/lang/String;
    move-result-object v1
    invoke-virtual {v0, v1}, Landroid/webkit/WebView;->loadUrl(Ljava/lang/String;)V
    invoke-virtual {p0, v0}, Lcom/zad/app/MainActivity;->setContentView(Landroid/view/View;)V
    sput-object p0, Lcom/zad/app/AudioService;->sink:Lcom/zad/app/Sink;
    return-void
.end method

.method public onBackPressed()V
    .registers 3
    iget-object v0, p0, Lcom/zad/app/MainActivity;->web:Landroid/webkit/WebView;
    if-eqz v0, :cond_exit
    invoke-virtual {v0}, Landroid/webkit/WebView;->canGoBack()Z
    move-result v1
    if-eqz v1, :cond_exit
    invoke-virtual {v0}, Landroid/webkit/WebView;->goBack()V
    return-void
    :cond_exit
    invoke-super {p0}, Landroid/app/Activity;->onBackPressed()V
    return-void
.end method

.method public onRequestPermissionsResult(I[Ljava/lang/String;[I)V
    .registers 6
    const/16 v0, 0x8
    if-ne p1, v0, :n8
    const-string v1, "window.onLocPerm&&onLocPerm()"
    invoke-virtual {p0, v1}, Lcom/zad/app/MainActivity;->js(Ljava/lang/String;)V
    return-void
    :n8
    const/16 v0, 0x9
    if-ne p1, v0, :r
    const-string v1, "window.onMicPerm&&onMicPerm(0)"
    if-eqz p3, :call
    array-length v0, p3
    if-lez v0, :call
    const/4 v0, 0x0
    aget v0, p3, v0
    if-nez v0, :call
    const-string v1, "window.onMicPerm&&onMicPerm(1)"
    :call
    invoke-virtual {p0, v1}, Lcom/zad/app/MainActivity;->js(Ljava/lang/String;)V
    :r
    return-void
.end method

.method protected onPause()V
    .registers 2
    invoke-super {p0}, Landroid/app/Activity;->onPause()V
    invoke-static {p0}, Lcom/zad/app/Rak;->pause(Landroid/app/Activity;)V
    invoke-static {p0}, Lcom/zad/app/Native;->recStop(Lcom/zad/app/MainActivity;)V
    const-string v0, "window.onSpeechPause&&onSpeechPause()"
    invoke-virtual {p0, v0}, Lcom/zad/app/MainActivity;->js(Ljava/lang/String;)V
    return-void
.end method

.method protected onResume()V
    .registers 1
    invoke-super {p0}, Landroid/app/Activity;->onResume()V
    invoke-static {p0}, Lcom/zad/app/Rak;->resume(Landroid/app/Activity;)V
    return-void
.end method

.method public js(Ljava/lang/String;)V
    .registers 4
    iget-object v0, p0, Lcom/zad/app/MainActivity;->web:Landroid/webkit/WebView;
    if-eqz v0, :r
    const/4 v1, 0x0
    invoke-virtual {v0, p1, v1}, Landroid/webkit/WebView;->evaluateJavascript(Ljava/lang/String;Landroid/webkit/ValueCallback;)V
    :r
    return-void
.end method

.method protected onActivityResult(IILandroid/content/Intent;)V
    .registers 5
    invoke-super {p0, p1, p2, p3}, Landroid/app/Activity;->onActivityResult(IILandroid/content/Intent;)V
    const/16 v0, 0x32
    if-ne p1, v0, :other
    invoke-static {p0, p2, p3}, Lcom/zad/app/Native;->speechResult(Lcom/zad/app/MainActivity;ILandroid/content/Intent;)V
    return-void
    :other
    invoke-static {p0, p1, p2, p3}, Lcom/zad/app/Adhan;->onResult(Landroid/app/Activity;IILandroid/content/Intent;)V
    return-void
.end method

.method protected onNewIntent(Landroid/content/Intent;)V
    .registers 2
    invoke-super {p0, p1}, Landroid/app/Activity;->onNewIntent(Landroid/content/Intent;)V
    invoke-virtual {p0, p1}, Lcom/zad/app/MainActivity;->setIntent(Landroid/content/Intent;)V
    invoke-static {p0, p1}, Lcom/zad/app/Adhan;->onNewIntent(Lcom/zad/app/Sink;Landroid/content/Intent;)V
    return-void
.end method
