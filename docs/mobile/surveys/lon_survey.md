# DoJa Bytecode Survey Report: `LoN.jar`

- **JAR File:** `LoN.jar` (487,415 bytes, SHA-256: `af86d4d354725495...`)
- **Total Classes:** 13
- **Non-Class Bundled Resources:** 237

## 1. JAM Descriptor Properties

- `AppClass` = `app.AppMain`
- `AppIcon` = `icon48.gif,icon96.gif`
- `AppMainTitle` = `icon160.gif`
- `AppName` = `MEGAMAN L.o.N.`
- `AppParam` = `10001`
- `AppTrace` = ``
- `AppVer` = `1.00.01`
- `CPName` = `CAPCOM`
- `DeniedMultiApp` = `all`
- `DrawArea` = `240x240`
- `AppSize` = `487415`
- `PackageURL` = `https://www.therockmanexezone.com/wp-json/exelon/`
- `SPsize` = `512000`
- `UseBrowser` = `launch`
- `UseNetwork` = `http`
- `LastModified` = `Thu, 17 Dec 2009 16:18:11`

## 2. ScratchPad (`.sp`) Analysis

- **Size:** 512,064 bytes (SHA-256: `08e9a6aa4e1af724...`)
- **Embedded MFi/MLD (`melo`) Audio Tracks Found:** 0
- **Embedded GIF Images Found:** 25

## 3. Class Hierarchy & Entry Points

- **`app/AppMain`** extends `com/nttdocomo/ui/IApplication` — 0 fields, 3 methods, 43 bytes of bytecode
- **`app/Attack`** extends `java/lang/Object` — 48 fields, 23 methods, 30,553 bytes of bytecode
- **`app/BtPanel`** extends `java/lang/Object` — 16 fields, 10 methods, 1,335 bytes of bytecode
- **`app/CpCanvas`** extends `com/nttdocomo/ui/Canvas` — 392 fields, 187 methods, 107,760 bytes of bytecode
- **`app/CpDataDownload`** extends `java/lang/Object` — 1 fields, 2 methods, 240 bytes of bytecode
- **`app/Edit`** extends `java/lang/Object` — 6 fields, 6 methods, 598 bytes of bytecode
- **`app/Ene`** extends `java/lang/Object` — 60 fields, 19 methods, 12,992 bytes of bytecode
- **`app/Folder`** extends `java/lang/Object` — 9 fields, 8 methods, 2,632 bytes of bytecode
- **`app/Okimono`** extends `java/lang/Object` — 25 fields, 11 methods, 2,621 bytes of bytecode
- **`app/Rock`** extends `java/lang/Object` — 46 fields, 21 methods, 3,638 bytes of bytecode
- **`app/Skill`** extends `java/lang/Object` — 4 fields, 1 methods, 152 bytes of bytecode
- **`app/Tip`** extends `java/lang/Object` — 15 fields, 13 methods, 948 bytes of bytecode
- **`app/Waza`** extends `java/lang/Object` — 12 fields, 1 methods, 240 bytes of bytecode

## 4. Main Loop & Frame Timing Candidates

- `app/AppMain.resume()V` -> calls `java/lang/System.currentTimeMillis`
- `app/CpCanvas.exe()V` -> calls `com/nttdocomo/ui/Graphics.lock, com/nttdocomo/ui/Graphics.unlock, java/lang/System.currentTimeMillis`
- `app/CpCanvas.Wait(I)V` -> calls `com/nttdocomo/ui/Graphics.lock, com/nttdocomo/ui/Graphics.unlock, java/lang/System.currentTimeMillis`
- `app/CpCanvas.SetUp()V` -> calls `com/nttdocomo/ui/Graphics.lock, com/nttdocomo/ui/Graphics.unlock, java/lang/System.currentTimeMillis, java/lang/Thread.sleep`
- `app/CpCanvas.Title2()V` -> calls `java/lang/System.currentTimeMillis`
- `app/CpCanvas.BattleMain()V` -> calls `com/nttdocomo/ui/Graphics.lock, com/nttdocomo/ui/Graphics.unlock, java/lang/System.currentTimeMillis`
- `app/CpCanvas.FieldMain()V` -> calls `java/lang/System.currentTimeMillis, java/lang/Thread.sleep`
- `app/CpCanvas.Machi()V` -> calls `java/lang/System.currentTimeMillis, java/lang/Thread.sleep`
- `app/CpCanvas.Audio2(II)V` -> calls `java/lang/Thread.sleep`
- `app/CpCanvas.NetData()V` -> calls `com/nttdocomo/ui/Graphics.lock, com/nttdocomo/ui/Graphics.unlock, java/lang/System.currentTimeMillis`
- `app/CpCanvas.Gage(I)V` -> calls `com/nttdocomo/ui/Graphics.lock, com/nttdocomo/ui/Graphics.unlock`
- `app/CpCanvas.Audio(II)V` -> calls `java/lang/Thread.sleep`
- `app/CpCanvas.syokai()V` -> calls `com/nttdocomo/ui/Graphics.lock, com/nttdocomo/ui/Graphics.unlock`

## 5. DoJa API Surface Area (`com.nttdocomo.*`)

- `com/nttdocomo/ui/Graphics.getColorOfRGB(III)I` (374 call sites)
- `com/nttdocomo/ui/Graphics.setColor(I)V` (351 call sites)
- `com/nttdocomo/ui/Graphics.fillRect(IIII)V` (294 call sites)
- `com/nttdocomo/ui/Graphics.drawImage(Lcom/nttdocomo/ui/Image;IIIIII)V` (77 call sites)
- `com/nttdocomo/ui/Font.stringWidth(Ljava/lang/String;)I` (45 call sites)
- `com/nttdocomo/ui/IApplication.getCurrentApp()Lcom/nttdocomo/ui/IApplication;` (28 call sites)
- `com/nttdocomo/ui/Image.setTransparentEnabled(Z)V` (19 call sites)
- `com/nttdocomo/ui/Image.setTransparentColor(I)V` (19 call sites)
- `com/nttdocomo/ui/Graphics.setFlipMode(I)V` (17 call sites)
- `com/nttdocomo/ui/Graphics.drawRect(IIII)V` (16 call sites)
- `com/nttdocomo/ui/IApplication.terminate()V` (15 call sites)
- `com/nttdocomo/ui/Graphics.drawImage(Lcom/nttdocomo/ui/Image;II)V` (14 call sites)
- `com/nttdocomo/ui/Graphics.drawScaledImage(Lcom/nttdocomo/ui/Image;IIIIIIII)V` (14 call sites)
- `com/nttdocomo/ui/Graphics.lock()V` (11 call sites)
- `com/nttdocomo/ui/AudioPresenter.stop()V` (11 call sites)
- `com/nttdocomo/ui/AudioPresenter.setAttribute(II)V` (11 call sites)
- `com/nttdocomo/ui/Graphics.unlock(Z)V` (9 call sites)
- `com/nttdocomo/ui/IApplication.launch(I[Ljava/lang/String;)V` (9 call sites)
- `com/nttdocomo/ui/AudioPresenter.getAudioPresenter(I)Lcom/nttdocomo/ui/AudioPresenter;` (9 call sites)
- `com/nttdocomo/io/HttpConnection.close()V` (8 call sites)
- `com/nttdocomo/ui/AudioPresenter.setSound(Lcom/nttdocomo/ui/MediaSound;)V` (5 call sites)
- `com/nttdocomo/ui/AudioPresenter.play()V` (5 call sites)
- `com/nttdocomo/ui/PhoneSystem.setAttribute(II)V` (4 call sites)
- `com/nttdocomo/io/HttpConnection.setRequestMethod(Ljava/lang/String;)V` (4 call sites)
- `com/nttdocomo/io/HttpConnection.connect()V` (4 call sites)
- `com/nttdocomo/io/HttpConnection.openInputStream()Ljava/io/InputStream;` (4 call sites)
- `com/nttdocomo/ui/PalettedImage.createPalettedImage([B)Lcom/nttdocomo/ui/PalettedImage;` (4 call sites)
- `com/nttdocomo/ui/PalettedImage.getPalette()Lcom/nttdocomo/ui/Palette;` (4 call sites)
- `com/nttdocomo/ui/Palette.setEntry(II)V` (4 call sites)
- `com/nttdocomo/util/JarInflater.<init>(Ljava/io/InputStream;)V` (4 call sites)
- `com/nttdocomo/util/JarInflater.getInputStream(Ljava/lang/String;)Ljava/io/InputStream;` (4 call sites)
- `com/nttdocomo/util/JarInflater.close()V` (4 call sites)
- `com/nttdocomo/ui/AudioPresenter.getCurrentTime()I` (4 call sites)
- `com/nttdocomo/ui/Image.createImage(II)Lcom/nttdocomo/ui/Image;` (3 call sites)
- `com/nttdocomo/ui/Image.getGraphics()Lcom/nttdocomo/ui/Graphics;` (3 call sites)
- `com/nttdocomo/ui/IApplication.getSourceURL()Ljava/lang/String;` (3 call sites)
- `com/nttdocomo/io/HttpConnection.getHeaderField(Ljava/lang/String;)Ljava/lang/String;` (3 call sites)
- `com/nttdocomo/ui/Font.getDescent()I` (3 call sites)
- `com/nttdocomo/ui/Graphics.drawString(Ljava/lang/String;II)V` (3 call sites)
- `com/nttdocomo/ui/Dialog.<init>(ILjava/lang/String;)V` (2 call sites)
- `com/nttdocomo/ui/Dialog.setText(Ljava/lang/String;)V` (2 call sites)
- `com/nttdocomo/ui/Dialog.show()I` (2 call sites)
- `com/nttdocomo/ui/Graphics.setFont(Lcom/nttdocomo/ui/Font;)V` (2 call sites)
- `com/nttdocomo/ui/MediaManager.getSound([B)Lcom/nttdocomo/ui/MediaSound;` (2 call sites)
- `com/nttdocomo/ui/MediaSound.use()V` (2 call sites)
- `com/nttdocomo/ui/IApplication.<init>()V` (1 call sites)
- `com/nttdocomo/ui/Display.setCurrent(Lcom/nttdocomo/ui/Frame;)V` (1 call sites)
- `com/nttdocomo/ui/Canvas.<init>()V` (1 call sites)
- `com/nttdocomo/ui/Graphics.setOrigin(II)V` (1 call sites)
- `com/nttdocomo/ui/Font.getFont(I)Lcom/nttdocomo/ui/Font;` (1 call sites)
- `com/nttdocomo/ui/PalettedImage.setPalette(Lcom/nttdocomo/ui/Palette;)V` (1 call sites)
- `com/nttdocomo/io/HttpConnection.setRequestProperty(Ljava/lang/String;Ljava/lang/String;)V` (1 call sites)
- `com/nttdocomo/io/HttpConnection.openOutputStream()Ljava/io/OutputStream;` (1 call sites)
- `com/nttdocomo/ui/MediaManager.getImage(Ljava/lang/String;)Lcom/nttdocomo/ui/MediaImage;` (1 call sites)
- `com/nttdocomo/ui/MediaImage.use()V` (1 call sites)
- `com/nttdocomo/ui/MediaImage.getImage()Lcom/nttdocomo/ui/Image;` (1 call sites)
- `com/nttdocomo/ui/IApplication.getArgs()[Ljava/lang/String;` (1 call sites)
- `com/nttdocomo/net/URLEncoder.encode(Ljava/lang/String;)Ljava/lang/String;` (1 call sites)

## 6. CLDC / Standard Java API Surface Area

- `java/lang/StringBuffer.append(Ljava/lang/String;)Ljava/lang/StringBuffer;` (265 call sites)
- `java/lang/StringBuffer.<init>()V` (151 call sites)
- `java/lang/StringBuffer.toString()Ljava/lang/String;` (151 call sites)
- `java/lang/StringBuffer.append(I)Ljava/lang/StringBuffer;` (142 call sites)
- `java/io/InputStream.read([B)I` (96 call sites)
- `java/util/Random.nextInt()I` (95 call sites)
- `java/lang/System.gc()V` (92 call sites)
- `java/io/InputStream.close()V` (50 call sites)
- `java/lang/String.getBytes()[B` (36 call sites)
- `java/io/InputStream.skip(J)J` (32 call sites)
- `java/io/PrintStream.println(Ljava/lang/String;)V` (27 call sites)
- `java/lang/System.currentTimeMillis()J` (19 call sites)
- `java/lang/StringBuffer.append(Ljava/lang/Object;)Ljava/lang/StringBuffer;` (18 call sites)
- `javax/microedition/io/Connector.openInputStream(Ljava/lang/String;)Ljava/io/InputStream;` (16 call sites)
- `java/io/OutputStream.close()V` (14 call sites)
- `java/lang/Object.<init>()V` (11 call sites)
- `java/io/OutputStream.flush()V` (11 call sites)
- `java/io/InputStream.read([BII)I` (10 call sites)
- `javax/microedition/io/Connector.openOutputStream(Ljava/lang/String;)Ljava/io/OutputStream;` (10 call sites)
- `java/io/OutputStream.write([BII)V` (10 call sites)
- `java/lang/String.compareTo(Ljava/lang/String;)I` (9 call sites)
- `java/lang/String.<init>([B)V` (8 call sites)
- `java/lang/Thread.sleep(J)V` (6 call sites)
- `java/lang/Thread.yield()V` (4 call sites)
- `java/lang/String.<init>([BII)V` (4 call sites)
- `java/io/DataOutputStream.flush()V` (3 call sites)
- `java/io/DataOutputStream.close()V` (3 call sites)
- `javax/microedition/io/Connector.open(Ljava/lang/String;I)Ljavax/microedition/io/Connection;` (2 call sites)
- `javax/microedition/io/Connector.openDataOutputStream(Ljava/lang/String;)Ljava/io/DataOutputStream;` (2 call sites)
- `java/io/DataOutputStream.writeInt(I)V` (2 call sites)
- `javax/microedition/io/Connector.openDataInputStream(Ljava/lang/String;)Ljava/io/DataInputStream;` (2 call sites)
- `java/io/DataInputStream.readInt()I` (2 call sites)
- `java/io/DataInputStream.close()V` (2 call sites)
- `javax/microedition/io/Connector.open(Ljava/lang/String;IZ)Ljavax/microedition/io/Connection;` (2 call sites)
- `java/lang/String.equals(Ljava/lang/Object;)Z` (2 call sites)
- `java/lang/String.indexOf(I)I` (2 call sites)
- `java/lang/String.indexOf(II)I` (2 call sites)
- `java/util/Calendar.getInstance()Ljava/util/Calendar;` (1 call sites)
- `java/util/Date.<init>()V` (1 call sites)
- `java/util/Calendar.setTime(Ljava/util/Date;)V` (1 call sites)
