.class public Lcom/zad/app/Native;
.super Ljava/lang/Object;

.method public constructor <init>()V
    .registers 1
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public static prefs(Landroid/content/Context;)Landroid/content/SharedPreferences;
    .registers 3
    const-string v0, "zad"
    const/4 v1, 0x0
    invoke-virtual {p0, v0, v1}, Landroid/content/Context;->getSharedPreferences(Ljava/lang/String;I)Landroid/content/SharedPreferences;
    move-result-object v0
    return-object v0
.end method
.method public static setReminders(Landroid/content/Context;Ljava/lang/String;)V
    .registers 6
    :try_start_0
    invoke-static {p0}, Lcom/zad/app/Native;->prefs(Landroid/content/Context;)Landroid/content/SharedPreferences;
    move-result-object v0
    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;
    move-result-object v0
    const-string v1, "rem"
    invoke-interface {v0, v1, p1}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;
    move-result-object v0
    const-string v1, "last"
    invoke-static {}, Ljava/lang/System;->currentTimeMillis()J
    move-result-wide v2
    invoke-interface {v0, v1, v2, v3}, Landroid/content/SharedPreferences$Editor;->putLong(Ljava/lang/String;J)Landroid/content/SharedPreferences$Editor;
    move-result-object v0
    invoke-interface {v0}, Landroid/content/SharedPreferences$Editor;->apply()V
    invoke-static {p0}, Lcom/zad/app/Alarm;->schedule(Landroid/content/Context;)V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0
    return-void
    :catch_0
    return-void
.end method
.method public static askNotif(Lcom/zad/app/MainActivity;)V
    .registers 5
    sget v0, Landroid/os/Build$VERSION;->SDK_INT:I
    const/16 v1, 0x21
    if-lt v0, v1, :skip
    const/4 v0, 0x1
    new-array v0, v0, [Ljava/lang/String;
    const/4 v1, 0x0
    const-string v2, "android.permission.POST_NOTIFICATIONS"
    aput-object v2, v0, v1
    const/4 v1, 0x7
    invoke-virtual {p0, v0, v1}, Lcom/zad/app/MainActivity;->requestPermissions([Ljava/lang/String;I)V
    :skip
    return-void
.end method

.method public static askLoc(Lcom/zad/app/MainActivity;)V
    .registers 4
    const/4 v0, 0x2
    new-array v0, v0, [Ljava/lang/String;
    const/4 v1, 0x0
    const-string v2, "android.permission.ACCESS_COARSE_LOCATION"
    aput-object v2, v0, v1
    const/4 v1, 0x1
    const-string v2, "android.permission.ACCESS_FINE_LOCATION"
    aput-object v2, v0, v1
    const/16 v1, 0x8
    invoke-virtual {p0, v0, v1}, Lcom/zad/app/MainActivity;->requestPermissions([Ljava/lang/String;I)V
    return-void
.end method

.method public static loc(Landroid/content/Context;)Ljava/lang/String;
    .registers 8
    :try_start_0
    const-string v0, "android.permission.ACCESS_COARSE_LOCATION"
    invoke-virtual {p0, v0}, Landroid/content/Context;->checkSelfPermission(Ljava/lang/String;)I
    move-result v0
    if-eqz v0, :ok
    const-string v0, "perm"
    return-object v0
    :ok
    const-string v0, "location"
    invoke-virtual {p0, v0}, Landroid/content/Context;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;
    move-result-object v0
    check-cast v0, Landroid/location/LocationManager;
    const-string v1, "network"
    invoke-virtual {v0, v1}, Landroid/location/LocationManager;->getLastKnownLocation(Ljava/lang/String;)Landroid/location/Location;
    move-result-object v1
    if-nez v1, :got
    const-string v1, "gps"
    invoke-virtual {v0, v1}, Landroid/location/LocationManager;->getLastKnownLocation(Ljava/lang/String;)Landroid/location/Location;
    move-result-object v1
    if-nez v1, :got
    const-string v1, "passive"
    invoke-virtual {v0, v1}, Landroid/location/LocationManager;->getLastKnownLocation(Ljava/lang/String;)Landroid/location/Location;
    move-result-object v1
    if-nez v1, :none
    :got
    new-instance v2, Ljava/lang/StringBuilder;
    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V
    invoke-virtual {v1}, Landroid/location/Location;->getLatitude()D
    move-result-wide v3
    invoke-virtual {v2, v3, v4}, Ljava/lang/StringBuilder;->append(D)Ljava/lang/StringBuilder;
    const-string v5, ","
    invoke-virtual {v2, v5}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v1}, Landroid/location/Location;->getLongitude()D
    move-result-wide v3
    invoke-virtual {v2, v3, v4}, Ljava/lang/StringBuilder;->append(D)Ljava/lang/StringBuilder;
    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v0
    return-object v0
    :none
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0
    :catch_0
    const-string v0, ""
    return-object v0
.end method

.method public static listen(Lcom/zad/app/MainActivity;Ljava/lang/String;)V
    .registers 6
    :try_start_0
    new-instance v0, Landroid/content/Intent;
    const-string v1, "android.speech.action.RECOGNIZE_SPEECH"
    invoke-direct {v0, v1}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V
    const-string v1, "android.speech.extra.LANGUAGE_MODEL"
    const-string v2, "free_form"
    invoke-virtual {v0, v1, v2}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
    const-string v1, "android.speech.extra.LANGUAGE"
    const-string v2, "ar-SA"
    invoke-virtual {v0, v1, v2}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
    const-string v1, "android.speech.extra.LANGUAGE_PREFERENCE"
    invoke-virtual {v0, v1, v2}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
    const-string v1, "android.speech.extra.MAX_RESULTS"
    const/4 v2, 0x5
    invoke-virtual {v0, v1, v2}, Landroid/content/Intent;->putExtra(Ljava/lang/String;I)Landroid/content/Intent;
    const-string v1, "android.speech.extra.PROMPT"
    invoke-virtual {v0, v1, p1}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
    const-string v1, "android.speech.extras.SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS"
    const-wide/16 v2, 0xbb8
    invoke-virtual {v0, v1, v2, v3}, Landroid/content/Intent;->putExtra(Ljava/lang/String;J)Landroid/content/Intent;
    const-string v1, "android.speech.extras.SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS"
    invoke-virtual {v0, v1, v2, v3}, Landroid/content/Intent;->putExtra(Ljava/lang/String;J)Landroid/content/Intent;
    const/16 v1, 0x32
    invoke-virtual {p0, v0, v1}, Lcom/zad/app/MainActivity;->startActivityForResult(Landroid/content/Intent;I)V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0
    return-void
    :catch_0
    const-string v0, "window.onSpeech&&onSpeech('ERR')"
    invoke-virtual {p0, v0}, Lcom/zad/app/MainActivity;->js(Ljava/lang/String;)V
    return-void
.end method

.method public static speechResult(Lcom/zad/app/MainActivity;ILandroid/content/Intent;)V
    .registers 7
    const-string v0, "window.onSpeech&&onSpeech(null)"
    :try_start_0
    const/4 v1, -0x1
    if-ne p1, v1, :send
    if-eqz p2, :send
    const-string v1, "android.speech.extra.RESULTS"
    invoke-virtual {p2, v1}, Landroid/content/Intent;->getStringArrayListExtra(Ljava/lang/String;)Ljava/util/ArrayList;
    move-result-object v1
    if-eqz v1, :send
    const-string v2, "\u0001"
    invoke-static {v2, v1}, Landroid/text/TextUtils;->join(Ljava/lang/CharSequence;Ljava/lang/Iterable;)Ljava/lang/String;
    move-result-object v2
    new-instance v3, Ljava/lang/StringBuilder;
    invoke-direct {v3}, Ljava/lang/StringBuilder;-><init>()V
    const-string v1, "window.onSpeech&&onSpeech("
    invoke-virtual {v3, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-static {v2}, Lorg/json/JSONObject;->quote(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v1
    invoke-virtual {v3, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    const-string v1, ")"
    invoke-virtual {v3, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v3}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v0
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0
    :catch_0
    :send
    invoke-virtual {p0, v0}, Lcom/zad/app/MainActivity;->js(Ljava/lang/String;)V
    return-void
.end method

.method public static recStart(Lcom/zad/app/MainActivity;)V
    .registers 6
    :try_start_0
    const-string v0, "android.permission.RECORD_AUDIO"
    invoke-virtual {p0, v0}, Lcom/zad/app/MainActivity;->checkSelfPermission(Ljava/lang/String;)I
    move-result v0
    if-eqz v0, :granted
    const/4 v0, 0x1
    new-array v0, v0, [Ljava/lang/String;
    const/4 v1, 0x0
    const-string v2, "android.permission.RECORD_AUDIO"
    aput-object v2, v0, v1
    const/16 v1, 0x9
    invoke-virtual {p0, v0, v1}, Lcom/zad/app/MainActivity;->requestPermissions([Ljava/lang/String;I)V
    return-void
    :granted
    invoke-static {p0}, Landroid/speech/SpeechRecognizer;->isRecognitionAvailable(Landroid/content/Context;)Z
    move-result v0
    if-nez v0, :avail
    const-string v0, "window.onSpeechErr&&onSpeechErr(-1)"
    invoke-virtual {p0, v0}, Lcom/zad/app/MainActivity;->js(Ljava/lang/String;)V
    return-void
    :avail
    iget-object v0, p0, Lcom/zad/app/MainActivity;->sr:Landroid/speech/SpeechRecognizer;
    if-nez v0, :have
    invoke-static {p0}, Landroid/speech/SpeechRecognizer;->createSpeechRecognizer(Landroid/content/Context;)Landroid/speech/SpeechRecognizer;
    move-result-object v0
    iput-object v0, p0, Lcom/zad/app/MainActivity;->sr:Landroid/speech/SpeechRecognizer;
    new-instance v1, Lcom/zad/app/Listener;
    invoke-direct {v1, p0}, Lcom/zad/app/Listener;-><init>(Lcom/zad/app/MainActivity;)V
    invoke-virtual {v0, v1}, Landroid/speech/SpeechRecognizer;->setRecognitionListener(Landroid/speech/RecognitionListener;)V
    :have
    new-instance v1, Landroid/content/Intent;
    const-string v2, "android.speech.action.RECOGNIZE_SPEECH"
    invoke-direct {v1, v2}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V
    const-string v2, "android.speech.extra.LANGUAGE_MODEL"
    const-string v3, "free_form"
    invoke-virtual {v1, v2, v3}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
    const-string v2, "android.speech.extra.LANGUAGE"
    const-string v3, "ar-SA"
    invoke-virtual {v1, v2, v3}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
    const-string v2, "android.speech.extra.LANGUAGE_PREFERENCE"
    invoke-virtual {v1, v2, v3}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
    const-string v2, "calling_package"
    const-string v3, "com.zad.app"
    invoke-virtual {v1, v2, v3}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
    const-string v2, "android.speech.extra.PARTIAL_RESULTS"
    const/4 v3, 0x1
    invoke-virtual {v1, v2, v3}, Landroid/content/Intent;->putExtra(Ljava/lang/String;Z)Landroid/content/Intent;
    const-string v2, "android.speech.extra.MAX_RESULTS"
    const/4 v3, 0x5
    invoke-virtual {v1, v2, v3}, Landroid/content/Intent;->putExtra(Ljava/lang/String;I)Landroid/content/Intent;
    const-string v2, "android.speech.extras.SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS"
    const-wide/16 v3, 0x9c4
    invoke-virtual {v1, v2, v3, v4}, Landroid/content/Intent;->putExtra(Ljava/lang/String;J)Landroid/content/Intent;
    const-string v2, "android.speech.extras.SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS"
    invoke-virtual {v1, v2, v3, v4}, Landroid/content/Intent;->putExtra(Ljava/lang/String;J)Landroid/content/Intent;
    invoke-virtual {v0, v1}, Landroid/speech/SpeechRecognizer;->startListening(Landroid/content/Intent;)V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0
    return-void
    :catch_0
    const-string v0, "window.onSpeechErr&&onSpeechErr(-2)"
    invoke-virtual {p0, v0}, Lcom/zad/app/MainActivity;->js(Ljava/lang/String;)V
    return-void
.end method

.method public static recStop(Lcom/zad/app/MainActivity;)V
    .registers 2
    :try_start_0
    iget-object v0, p0, Lcom/zad/app/MainActivity;->sr:Landroid/speech/SpeechRecognizer;
    if-eqz v0, :r
    invoke-virtual {v0}, Landroid/speech/SpeechRecognizer;->cancel()V
    :r
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0
    :catch_0
    return-void
.end method
