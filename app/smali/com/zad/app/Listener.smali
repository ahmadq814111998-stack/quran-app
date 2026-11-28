.class public Lcom/zad/app/Listener;
.super Ljava/lang/Object;
.implements Landroid/speech/RecognitionListener;

.field private act:Lcom/zad/app/MainActivity;

.method public constructor <init>(Lcom/zad/app/MainActivity;)V
    .registers 2
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, Lcom/zad/app/Listener;->act:Lcom/zad/app/MainActivity;
    return-void
.end method

.method private static joined(Landroid/os/Bundle;)Ljava/lang/String;
    .registers 4
    if-eqz p0, :none
    const-string v0, "results_recognition"
    invoke-virtual {p0, v0}, Landroid/os/Bundle;->getStringArrayList(Ljava/lang/String;)Ljava/util/ArrayList;
    move-result-object v0
    if-eqz v0, :none
    const-string v1, "\u0001"
    invoke-static {v1, v0}, Landroid/text/TextUtils;->join(Ljava/lang/CharSequence;Ljava/lang/Iterable;)Ljava/lang/String;
    move-result-object v1
    invoke-static {v1}, Lorg/json/JSONObject;->quote(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v1
    return-object v1
    :none
    const-string v0, "null"
    return-object v0
.end method

.method private call(Ljava/lang/String;Ljava/lang/String;)V
    .registers 5
    new-instance v0, Ljava/lang/StringBuilder;
    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V
    const-string v1, "window."
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v1, "&&"
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v1, "("
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v0, p2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v1, ")"
    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v0
    iget-object v1, p0, Lcom/zad/app/Listener;->act:Lcom/zad/app/MainActivity;
    invoke-virtual {v1, v0}, Lcom/zad/app/MainActivity;->js(Ljava/lang/String;)V
    return-void
.end method

.method public onReadyForSpeech(Landroid/os/Bundle;)V
    .registers 4
    const-string v0, "onSpeechReady"
    const-string v1, ""
    invoke-direct {p0, v0, v1}, Lcom/zad/app/Listener;->call(Ljava/lang/String;Ljava/lang/String;)V
    return-void
.end method

.method public onBeginningOfSpeech()V
    .registers 1
    return-void
.end method

.method public onRmsChanged(F)V
    .registers 2
    return-void
.end method

.method public onBufferReceived([B)V
    .registers 2
    return-void
.end method

.method public onEndOfSpeech()V
    .registers 3
    const-string v0, "onSpeechEnd"
    const-string v1, ""
    invoke-direct {p0, v0, v1}, Lcom/zad/app/Listener;->call(Ljava/lang/String;Ljava/lang/String;)V
    return-void
.end method

.method public onError(I)V
    .registers 4
    invoke-static {p1}, Ljava/lang/String;->valueOf(I)Ljava/lang/String;
    move-result-object v1
    const-string v0, "onSpeechErr"
    invoke-direct {p0, v0, v1}, Lcom/zad/app/Listener;->call(Ljava/lang/String;Ljava/lang/String;)V
    return-void
.end method

.method public onResults(Landroid/os/Bundle;)V
    .registers 4
    invoke-static {p1}, Lcom/zad/app/Listener;->joined(Landroid/os/Bundle;)Ljava/lang/String;
    move-result-object v1
    const-string v0, "onSpeech"
    invoke-direct {p0, v0, v1}, Lcom/zad/app/Listener;->call(Ljava/lang/String;Ljava/lang/String;)V
    return-void
.end method

.method public onPartialResults(Landroid/os/Bundle;)V
    .registers 4
    invoke-static {p1}, Lcom/zad/app/Listener;->joined(Landroid/os/Bundle;)Ljava/lang/String;
    move-result-object v1
    const-string v0, "onSpeechPart"
    invoke-direct {p0, v0, v1}, Lcom/zad/app/Listener;->call(Ljava/lang/String;Ljava/lang/String;)V
    return-void
.end method

.method public onEvent(ILandroid/os/Bundle;)V
    .registers 3
    return-void
.end method
