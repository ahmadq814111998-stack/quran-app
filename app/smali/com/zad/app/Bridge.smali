.class public Lcom/zad/app/Bridge;
.super Ljava/lang/Object;

.field private act:Lcom/zad/app/MainActivity;

.method public constructor <init>(Lcom/zad/app/MainActivity;)V
    .registers 2
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    return-void
.end method

.method public setReminders(Ljava/lang/String;)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/Native;->setReminders(Landroid/content/Context;Ljava/lang/String;)V
    return-void
.end method

.method private post(I)V
    .registers 4
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    new-instance v1, Lcom/zad/app/Task;
    invoke-direct {v1, v0, p1}, Lcom/zad/app/Task;-><init>(Lcom/zad/app/MainActivity;I)V
    invoke-virtual {v0, v1}, Lcom/zad/app/MainActivity;->runOnUiThread(Ljava/lang/Runnable;)V
    return-void
.end method

.method public askNotif()V
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    const/4 v0, 0x3
    invoke-direct {p0, v0}, Lcom/zad/app/Bridge;->post(I)V
    return-void
.end method

.method public askLoc()V
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    const/4 v0, 0x4
    invoke-direct {p0, v0}, Lcom/zad/app/Bridge;->post(I)V
    return-void
.end method

.method public loc()Ljava/lang/String;
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Native;->loc(Landroid/content/Context;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public listen(Ljava/lang/String;)V
    .registers 5
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    new-instance v1, Lcom/zad/app/Task;
    const/4 v2, 0x5
    invoke-direct {v1, v0, v2}, Lcom/zad/app/Task;-><init>(Lcom/zad/app/MainActivity;I)V
    iput-object p1, v1, Lcom/zad/app/Task;->s:Ljava/lang/String;
    invoke-virtual {v0, v1}, Lcom/zad/app/MainActivity;->runOnUiThread(Ljava/lang/Runnable;)V
    return-void
.end method

.method public recStart()V
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    const/4 v0, 0x6
    invoke-direct {p0, v0}, Lcom/zad/app/Bridge;->post(I)V
    return-void
.end method

.method public recStop()V
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    const/4 v0, 0x7
    invoke-direct {p0, v0}, Lcom/zad/app/Bridge;->post(I)V
    return-void
.end method

.method public updState()Ljava/lang/String;
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Updater;->json(Landroid/content/Context;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public updCheck(Z)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/Updater;->checkAsync(Landroid/content/Context;Z)V
    return-void
.end method

.method public updInstall()V
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Updater;->installAsync(Landroid/content/Context;)V
    return-void
.end method

.method public qPlay(Ljava/lang/String;)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/AudioService;->play(Landroid/content/Context;Ljava/lang/String;)V
    return-void
.end method

.method public qCtl(Ljava/lang/String;)V
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    invoke-static {p1}, Lcom/zad/app/AudioService;->ctl(Ljava/lang/String;)V
    return-void
.end method

.method public qState()Ljava/lang/String;
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    invoke-static {}, Lcom/zad/app/AudioService;->state()Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public pickAdhan(Ljava/lang/String;)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/Adhan;->pick(Landroid/app/Activity;Ljava/lang/String;)V
    return-void
.end method

.method public adhanClear(Ljava/lang/String;)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/Adhan;->clear(Landroid/content/Context;Ljava/lang/String;)V
    return-void
.end method

.method public adhanTest(Ljava/lang/String;)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/Adhan;->test(Landroid/content/Context;Ljava/lang/String;)V
    return-void
.end method

.method public adhanStop()V
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Adhan;->stop(Landroid/content/Context;)V
    return-void
.end method

.method public openBattery()V
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Adhan;->battery(Landroid/content/Context;)V
    return-void
.end method

.method public adhanInfo()Ljava/lang/String;
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Adhan;->info(Landroid/content/Context;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public pickDua(Ljava/lang/String;)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/Adhan;->pickDua(Landroid/app/Activity;Ljava/lang/String;)V
    return-void
.end method

.method public adhanDownload(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)V
    .registers 5
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1, p2, p3}, Lcom/zad/app/Adhan;->download(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)V
    return-void
.end method

.method public shareText(Ljava/lang/String;)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/Adhan;->share(Landroid/app/Activity;Ljava/lang/String;)V
    return-void
.end method

.method public qDl(Ljava/lang/String;Ljava/lang/String;)V
    .registers 4
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1, p2}, Lcom/zad/app/QDl;->download(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)V
    return-void
.end method

.method public qDlCancel()V
    .registers 1
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    invoke-static {}, Lcom/zad/app/QDl;->cancel()V
    return-void
.end method

.method public qDlList(Ljava/lang/String;)Ljava/lang/String;
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/QDl;->list(Landroid/content/Context;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public qDlDel(Ljava/lang/String;Ljava/lang/String;)V
    .registers 4
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1, p2}, Lcom/zad/app/QDl;->delete(Landroid/content/Context;Ljava/lang/String;Ljava/lang/String;)V
    return-void
.end method

.method public shareImage(Ljava/lang/String;Ljava/lang/String;)V
    .registers 4
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1, p2}, Lcom/zad/app/Adhan;->shareImage(Landroid/app/Activity;Ljava/lang/String;Ljava/lang/String;)V
    return-void
.end method

.method public shareFile(Ljava/lang/String;Ljava/lang/String;)V
    .registers 4
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1, p2}, Lcom/zad/app/Adhan;->shareFile(Landroid/app/Activity;Ljava/lang/String;Ljava/lang/String;)V
    return-void
.end method

.method public shareBegin(Ljava/lang/String;)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/Adhan;->shareBegin(Landroid/app/Activity;Ljava/lang/String;)V
    return-void
.end method

.method public shareChunk(Ljava/lang/String;)V
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    invoke-static {p1}, Lcom/zad/app/Adhan;->shareChunk(Ljava/lang/String;)V
    return-void
.end method

.method public shareEnd()V
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Adhan;->shareEnd(Landroid/app/Activity;)V
    return-void
.end method

.method public locFresh()V
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Loc;->locFresh(Landroid/content/Context;)V
    return-void
.end method

.method public compass(ZDD)V
    .registers 6
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object p0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static/range {p0 .. p5}, Lcom/zad/app/Loc;->compass(Landroid/content/Context;ZDD)V
    return-void
.end method

.method public rakah(Z)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/Rak;->rakah(Landroid/content/Context;Z)V
    return-void
.end method

.method public recStart2(I)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/Rec;->start(Landroid/content/Context;I)V
    return-void
.end method

.method public recStop2()V
    .registers 1
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    invoke-static {}, Lcom/zad/app/Rec;->stop()V
    return-void
.end method

.method public recStart3(ILjava/lang/String;)V
    .registers 4
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1, p2}, Lcom/zad/app/Rec;->start(Landroid/content/Context;ILjava/lang/String;)V
    return-void
.end method

.method public tqDownload()V
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Tq;->download(Landroid/content/Context;)V
    return-void
.end method

.method public tqCancel()V
    .registers 1
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    invoke-static {}, Lcom/zad/app/Tq;->cancel()V
    return-void
.end method

.method public tqDelete()V
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Tq;->delete(Landroid/content/Context;)V
    return-void
.end method

.method public tqReady()Z
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Tq;->ready(Landroid/content/Context;)Z
    move-result v0
    return v0
.end method

.method public tqMic()Z
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Tq;->mic(Landroid/content/Context;)Z
    move-result v0
    return v0
.end method

.method public dDl(Ljava/lang/String;)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/DDl;->download(Landroid/content/Context;Ljava/lang/String;)V
    return-void
.end method

.method public dDlSize(Ljava/lang/String;)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/DDl;->size(Landroid/content/Context;Ljava/lang/String;)V
    return-void
.end method

.method public dDlList()Ljava/lang/String;
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/DDl;->list(Landroid/content/Context;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public dDlDel(Ljava/lang/String;)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/DDl;->delete(Landroid/content/Context;Ljava/lang/String;)V
    return-void
.end method

.method public dDlCancel()V
    .registers 1
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    invoke-static {}, Lcom/zad/app/DDl;->cancel()V
    return-void
.end method

.method public diag()Ljava/lang/String;
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Diag;->info(Landroid/content/Context;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public dProbe(Ljava/lang/String;)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/Diag;->probe(Landroid/content/Context;Ljava/lang/String;)V
    return-void
.end method

.method public openSet(Ljava/lang/String;)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/Diag;->open(Landroid/content/Context;Ljava/lang/String;)V
    return-void
.end method

.method public volInfo()Ljava/lang/String;
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Vol;->info(Landroid/content/Context;)Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method

.method public volSet(Ljava/lang/String;)V
    .registers 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0, p1}, Lcom/zad/app/Vol;->set(Landroid/content/Context;Ljava/lang/String;)V
    return-void
.end method

.method public openFsi()V
    .registers 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation
    iget-object v0, p0, Lcom/zad/app/Bridge;->act:Lcom/zad/app/MainActivity;
    invoke-static {v0}, Lcom/zad/app/Adhan;->openFsi(Landroid/content/Context;)V
    return-void
.end method
