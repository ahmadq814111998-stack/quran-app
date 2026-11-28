.class public Lcom/zad/app/Task;
.super Ljava/lang/Object;
.implements Ljava/lang/Runnable;

.field private act:Lcom/zad/app/MainActivity;
.field private op:I
.field public s:Ljava/lang/String;

.method public constructor <init>(Lcom/zad/app/MainActivity;I)V
    .registers 3
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    iput-object p1, p0, Lcom/zad/app/Task;->act:Lcom/zad/app/MainActivity;
    iput p2, p0, Lcom/zad/app/Task;->op:I
    return-void
.end method

.method public run()V
    .registers 4
    iget-object v0, p0, Lcom/zad/app/Task;->act:Lcom/zad/app/MainActivity;
    iget v1, p0, Lcom/zad/app/Task;->op:I
    :try_start_0
    const/4 v2, 0x3
    if-ne v1, v2, :not3
    invoke-static {v0}, Lcom/zad/app/Native;->askNotif(Lcom/zad/app/MainActivity;)V
    goto :end
    :not3
    const/4 v2, 0x5
    if-ne v1, v2, :not5
    iget-object v2, p0, Lcom/zad/app/Task;->s:Ljava/lang/String;
    invoke-static {v0, v2}, Lcom/zad/app/Native;->listen(Lcom/zad/app/MainActivity;Ljava/lang/String;)V
    goto :end
    :not5
    const/4 v2, 0x6
    if-ne v1, v2, :not6
    invoke-static {v0}, Lcom/zad/app/Native;->recStart(Lcom/zad/app/MainActivity;)V
    goto :end
    :not6
    const/4 v2, 0x7
    if-ne v1, v2, :not7
    invoke-static {v0}, Lcom/zad/app/Native;->recStop(Lcom/zad/app/MainActivity;)V
    goto :end
    :not7
    invoke-static {v0}, Lcom/zad/app/Native;->askLoc(Lcom/zad/app/MainActivity;)V
    :end
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0
    return-void
    :catch_0
    return-void
.end method
