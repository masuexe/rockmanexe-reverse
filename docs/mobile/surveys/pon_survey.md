# DoJa Bytecode Survey Report: `PoN.jar`

- **JAR File:** `PoN.jar` (408,660 bytes, SHA-256: `b04937ecba41462d...`)
- **Total Classes:** 14
- **Non-Class Bundled Resources:** 309

## 1. JAM Descriptor Properties

- `AppClass` = `app.AppMain`
- `AppIcon` = `icon48.gif,icon96.gif`
- `AppMainTitle` = `icon160.gif`
- `AppName` = `MEGAMAN P.o.N.`
- `AppParam` = `10000`
- `AppTrace` = ``
- `AppVer` = `1.00.00`
- `CPName` = `CAPCOM`
- `DeniedMultiApp` = `all`
- `DrawArea` = `240x240`
- `AppSize` = `408660`
- `PackageURL` = `https://www.therockmanexezone.com/wp-json/exepon/`
- `SPsize` = `511900`
- `UseBrowser` = `launch`
- `UseNetwork` = `http`
- `LastModified` = `Tue, 28 Jul 2009 16:58:18`

## 2. ScratchPad (`.sp`) Analysis

- **Size:** 511,964 bytes (SHA-256: `43292f21157e2cbf...`)
- **Embedded MFi/MLD (`melo`) Audio Tracks Found:** 0
- **Embedded GIF Images Found:** 64

## 3. Class Hierarchy & Entry Points

- **`app/AppMain`** extends `com/nttdocomo/ui/IApplication` — 0 fields, 3 methods, 37 bytes of bytecode
- **`app/Attack`** extends `java/lang/Object` — 51 fields, 26 methods, 21,760 bytes of bytecode
- **`app/BtPanel`** extends `java/lang/Object` — 15 fields, 10 methods, 1,306 bytes of bytecode
- **`app/CpCanvas`** extends `com/nttdocomo/ui/Canvas` — 397 fields, 169 methods, 106,539 bytes of bytecode
- **`app/CpDataDownload`** extends `java/lang/Object` — 1 fields, 2 methods, 266 bytes of bytecode
- **`app/Edit`** extends `java/lang/Object` — 8 fields, 7 methods, 915 bytes of bytecode
- **`app/Ene`** extends `java/lang/Object` — 67 fields, 21 methods, 11,987 bytes of bytecode
- **`app/Folder`** extends `java/lang/Object` — 9 fields, 7 methods, 2,661 bytes of bytecode
- **`app/Mail`** extends `java/lang/Object` — 11 fields, 2 methods, 244 bytes of bytecode
- **`app/Okimono`** extends `java/lang/Object` — 24 fields, 10 methods, 1,693 bytes of bytecode
- **`app/Rock`** extends `java/lang/Object` — 56 fields, 20 methods, 3,436 bytes of bytecode
- **`app/Skill`** extends `java/lang/Object` — 4 fields, 1 methods, 152 bytes of bytecode
- **`app/Tip`** extends `java/lang/Object` — 10 fields, 11 methods, 624 bytes of bytecode
- **`app/Waza`** extends `java/lang/Object` — 14 fields, 3 methods, 347 bytes of bytecode

## 4. Main Loop & Frame Timing Candidates

- `app/CpCanvas.exe()V` -> calls `com/nttdocomo/ui/Graphics.lock, com/nttdocomo/ui/Graphics.unlock, java/lang/System.currentTimeMillis`
- `app/CpCanvas.Wait(I)V` -> calls `com/nttdocomo/ui/Graphics.lock, com/nttdocomo/ui/Graphics.unlock, java/lang/System.currentTimeMillis`
- `app/CpCanvas.SetUp()V` -> calls `com/nttdocomo/ui/Graphics.lock, com/nttdocomo/ui/Graphics.unlock, java/lang/System.currentTimeMillis, java/lang/Thread.sleep`
- `app/CpCanvas.DrawBar(II)V` -> calls `com/nttdocomo/ui/Graphics.lock, com/nttdocomo/ui/Graphics.unlock`
- `app/CpCanvas.BattleMain()V` -> calls `com/nttdocomo/ui/Graphics.lock, com/nttdocomo/ui/Graphics.unlock, java/lang/System.currentTimeMillis`
- `app/CpCanvas.FieldMain()V` -> calls `java/lang/System.currentTimeMillis, java/lang/Thread.sleep`
- `app/CpCanvas.Machi()V` -> calls `com/nttdocomo/ui/Graphics.unlock, java/lang/System.currentTimeMillis, java/lang/Thread.sleep`
- `app/CpCanvas.ZokuMain()V` -> calls `java/lang/System.currentTimeMillis`
- `app/CpCanvas.NetData()V` -> calls `com/nttdocomo/ui/Graphics.lock, com/nttdocomo/ui/Graphics.unlock, java/lang/System.currentTimeMillis`
- `app/CpCanvas.Audio(II)V` -> calls `java/lang/Thread.sleep`
- `app/CpCanvas.syokai()V` -> calls `com/nttdocomo/ui/Graphics.lock, com/nttdocomo/ui/Graphics.unlock`

## 5. DoJa API Surface Area (`com.nttdocomo.*`)

- `com/nttdocomo/ui/Graphics.getColorOfRGB(III)I` (315 call sites)
- `com/nttdocomo/ui/Graphics.setColor(I)V` (314 call sites)
- `com/nttdocomo/ui/Graphics.fillRect(IIII)V` (239 call sites)
- `com/nttdocomo/ui/Font.stringWidth(Ljava/lang/String;)I` (55 call sites)
- `com/nttdocomo/ui/Graphics.drawImage(Lcom/nttdocomo/ui/Image;IIIIII)V` (35 call sites)
- `com/nttdocomo/ui/IApplication.getCurrentApp()Lcom/nttdocomo/ui/IApplication;` (28 call sites)
- `com/nttdocomo/ui/Graphics.drawImage(Lcom/nttdocomo/ui/Image;II)V` (28 call sites)
- `com/nttdocomo/ui/IApplication.terminate()V` (14 call sites)
- `com/nttdocomo/ui/Graphics.drawScaledImage(Lcom/nttdocomo/ui/Image;IIIIIIII)V` (14 call sites)
- `com/nttdocomo/ui/Graphics.lock()V` (12 call sites)
- `com/nttdocomo/ui/Graphics.unlock(Z)V` (12 call sites)
- `com/nttdocomo/io/HttpConnection.close()V` (11 call sites)
- `com/nttdocomo/ui/IApplication.launch(I[Ljava/lang/String;)V` (10 call sites)
- `com/nttdocomo/ui/AudioPresenter.setAttribute(II)V` (10 call sites)
- `com/nttdocomo/ui/Graphics.drawRect(IIII)V` (10 call sites)
- `com/nttdocomo/ui/Graphics.setFlipMode(I)V` (8 call sites)
- `com/nttdocomo/ui/AudioPresenter.getAudioPresenter(I)Lcom/nttdocomo/ui/AudioPresenter;` (7 call sites)
- `com/nttdocomo/ui/AudioPresenter.stop()V` (6 call sites)
- `com/nttdocomo/io/HttpConnection.setRequestMethod(Ljava/lang/String;)V` (5 call sites)
- `com/nttdocomo/io/HttpConnection.connect()V` (5 call sites)
- `com/nttdocomo/io/HttpConnection.openInputStream()Ljava/io/InputStream;` (5 call sites)
- `com/nttdocomo/ui/PhoneSystem.setAttribute(II)V` (4 call sites)
- `com/nttdocomo/io/HttpConnection.getHeaderField(Ljava/lang/String;)Ljava/lang/String;` (4 call sites)
- `com/nttdocomo/ui/AudioPresenter.setSound(Lcom/nttdocomo/ui/MediaSound;)V` (4 call sites)
- `com/nttdocomo/ui/PalettedImage.getPalette()Lcom/nttdocomo/ui/Palette;` (4 call sites)
- `com/nttdocomo/ui/Image.createImage(II)Lcom/nttdocomo/ui/Image;` (3 call sites)
- `com/nttdocomo/ui/Image.getGraphics()Lcom/nttdocomo/ui/Graphics;` (3 call sites)
- `com/nttdocomo/ui/IApplication.getSourceURL()Ljava/lang/String;` (3 call sites)
- `com/nttdocomo/ui/PalettedImage.createPalettedImage([B)Lcom/nttdocomo/ui/PalettedImage;` (3 call sites)
- `com/nttdocomo/util/JarInflater.<init>(Ljava/io/InputStream;)V` (3 call sites)
- `com/nttdocomo/util/JarInflater.getInputStream(Ljava/lang/String;)Ljava/io/InputStream;` (3 call sites)
- `com/nttdocomo/util/JarInflater.close()V` (3 call sites)
- `com/nttdocomo/ui/AudioPresenter.play()V` (3 call sites)
- `com/nttdocomo/ui/AudioPresenter.getCurrentTime()I` (3 call sites)
- `com/nttdocomo/ui/Font.getDescent()I` (3 call sites)
- `com/nttdocomo/ui/Graphics.drawString(Ljava/lang/String;II)V` (3 call sites)
- `com/nttdocomo/ui/Graphics.setFont(Lcom/nttdocomo/ui/Font;)V` (2 call sites)
- `com/nttdocomo/ui/MediaManager.getImage(Ljava/lang/String;)Lcom/nttdocomo/ui/MediaImage;` (2 call sites)
- `com/nttdocomo/ui/MediaImage.use()V` (2 call sites)
- `com/nttdocomo/ui/MediaImage.getImage()Lcom/nttdocomo/ui/Image;` (2 call sites)
- `com/nttdocomo/ui/MediaManager.getSound([B)Lcom/nttdocomo/ui/MediaSound;` (2 call sites)
- `com/nttdocomo/ui/MediaSound.use()V` (2 call sites)
- `com/nttdocomo/io/HttpConnection.setRequestProperty(Ljava/lang/String;Ljava/lang/String;)V` (2 call sites)
- `com/nttdocomo/io/HttpConnection.openOutputStream()Ljava/io/OutputStream;` (2 call sites)
- `com/nttdocomo/ui/IApplication.<init>()V` (1 call sites)
- `com/nttdocomo/ui/Display.setCurrent(Lcom/nttdocomo/ui/Frame;)V` (1 call sites)
- `com/nttdocomo/ui/Canvas.<init>()V` (1 call sites)
- `com/nttdocomo/ui/Graphics.setOrigin(II)V` (1 call sites)
- `com/nttdocomo/ui/Font.getFont(I)Lcom/nttdocomo/ui/Font;` (1 call sites)
- `com/nttdocomo/ui/Palette.setEntry(II)V` (1 call sites)
- `com/nttdocomo/ui/PalettedImage.setPalette(Lcom/nttdocomo/ui/Palette;)V` (1 call sites)
- `com/nttdocomo/ui/Dialog.<init>(ILjava/lang/String;)V` (1 call sites)
- `com/nttdocomo/ui/Dialog.setText(Ljava/lang/String;)V` (1 call sites)
- `com/nttdocomo/ui/Dialog.show()I` (1 call sites)
- `com/nttdocomo/ui/IApplication.getArgs()[Ljava/lang/String;` (1 call sites)
- `com/nttdocomo/net/URLEncoder.encode(Ljava/lang/String;)Ljava/lang/String;` (1 call sites)

## 6. CLDC / Standard Java API Surface Area

- `java/lang/StringBuffer.append(Ljava/lang/String;)Ljava/lang/StringBuffer;` (329 call sites)
- `java/lang/StringBuffer.<init>()V` (192 call sites)
- `java/lang/StringBuffer.toString()Ljava/lang/String;` (192 call sites)
- `java/lang/StringBuffer.append(I)Ljava/lang/StringBuffer;` (186 call sites)
- `java/util/Random.nextInt()I` (109 call sites)
- `java/lang/System.gc()V` (102 call sites)
- `java/io/InputStream.read([B)I` (90 call sites)
- `java/io/InputStream.close()V` (57 call sites)
- `java/io/InputStream.skip(J)J` (31 call sites)
- `java/lang/String.getBytes()[B` (30 call sites)
- `java/io/PrintStream.println(Ljava/lang/String;)V` (23 call sites)
- `java/io/OutputStream.close()V` (23 call sites)
- `java/lang/System.currentTimeMillis()J` (19 call sites)
- `java/io/OutputStream.flush()V` (17 call sites)
- `java/lang/StringBuffer.append(Ljava/lang/Object;)Ljava/lang/StringBuffer;` (16 call sites)
- `javax/microedition/io/Connector.openOutputStream(Ljava/lang/String;)Ljava/io/OutputStream;` (16 call sites)
- `java/io/OutputStream.write([BII)V` (16 call sites)
- `javax/microedition/io/Connector.openInputStream(Ljava/lang/String;)Ljava/io/InputStream;` (15 call sites)
- `java/lang/Object.<init>()V` (12 call sites)
- `java/lang/String.compareTo(Ljava/lang/String;)I` (12 call sites)
- `java/io/InputStream.read([BII)I` (10 call sites)
- `java/lang/String.<init>([B)V` (10 call sites)
- `java/lang/Thread.sleep(J)V` (5 call sites)
- `java/io/InputStream.read()I` (4 call sites)
- `java/lang/String.<init>([BII)V` (3 call sites)
- `javax/microedition/io/Connector.open(Ljava/lang/String;IZ)Ljavax/microedition/io/Connection;` (3 call sites)
- `javax/microedition/io/Connector.openDataInputStream(Ljava/lang/String;)Ljava/io/DataInputStream;` (3 call sites)
- `java/io/DataInputStream.readInt()I` (3 call sites)
- `java/io/DataInputStream.close()V` (3 call sites)
- `java/lang/Thread.yield()V` (2 call sites)
- `javax/microedition/io/Connector.open(Ljava/lang/String;I)Ljavax/microedition/io/Connection;` (2 call sites)
- `java/io/OutputStream.write([B)V` (2 call sites)
- `javax/microedition/io/Connector.openDataOutputStream(Ljava/lang/String;)Ljava/io/DataOutputStream;` (2 call sites)
- `java/io/DataOutputStream.writeInt(I)V` (2 call sites)
- `java/io/DataOutputStream.flush()V` (2 call sites)
- `java/io/DataOutputStream.close()V` (2 call sites)
- `java/lang/String.equals(Ljava/lang/Object;)Z` (2 call sites)
- `java/lang/String.indexOf(I)I` (2 call sites)
- `java/lang/String.indexOf(II)I` (2 call sites)
- `java/util/Calendar.getInstance()Ljava/util/Calendar;` (1 call sites)
