from pathlib import Path
p=Path("aura-android/app/src/main")
j=p/"java/com/aura/reminder"
def patch(path, pairs):
    s=path.read_text()
    for a,b in pairs:
        if a not in s: raise RuntimeError(f"Missing expected source in {path}: {a[:100]}")
        s=s.replace(a,b,1)
    path.write_text(s)

patch(Path("aura-android/app/build.gradle"),[("versionCode 1; versionName '0.1'","versionCode 3; versionName '0.3'")])
patch(j/"MainActivity.java",[
("private int currentId=-1;", "private int currentId=-1; private Store.Item original;"),
('new LinearLayout.LayoutParams(-1,dp(50))','new LinearLayout.LayoutParams(-1,-2)'),
('private void home(){','''private void reminderCard(Store.Item i){
  LinearLayout c=new LinearLayout(this); c.setOrientation(LinearLayout.VERTICAL);
  c.setPadding(dp(16),dp(14),dp(16),dp(14)); c.setBackground(bg(CARD,16));
  LinearLayout.LayoutParams cp=new LinearLayout.LayoutParams(-1,-2);cp.bottomMargin=dp(12);root.addView(c,cp);
  TextView status=new TextView(this);status.setText(i.state.equals("done")?"COMPLETED":i.state.equals("due")?"DUE NOW":"SCHEDULED");status.setTextColor(i.state.equals("due")?0xffffbd70:i.state.equals("done")?0xffa9b8c9:ACCENT);status.setTextSize(11);status.setTypeface(null,Typeface.BOLD);c.addView(status);
  TextView t=new TextView(this);t.setText(i.title);t.setTextColor(INK);t.setTextSize(19);t.setTypeface(null,Typeface.BOLD);t.setPadding(0,dp(5),0,dp(5));c.addView(t);
  TextView meta=new TextView(this);meta.setText(format(i.when)+"\\n"+(i.voice.startsWith("Strict")?"Strict voice":i.voice.equals("Imported audio")?"Custom audio":"Assistant voice")+(!i.image.isEmpty()?"  •  Screenshot":""));meta.setTextColor(MUTED);meta.setTextSize(13);c.addView(meta);
  c.setClickable(true);c.setFocusable(true);c.setOnClickListener(v->detail(i.id));
 }
 private void home(){'''.replace("\\\\n","\\n")),
('String indicator=i.state.equals("done")?"Done":i.state.equals("due")?"Due":"Scheduled";button(i.title+"  ·  "+indicator+"\\n"+format(i.when),()->detail(i.id));','reminderCard(i);'),
('if(!image.isEmpty())new File(image).delete();if(!audio.isEmpty())new File(audio).delete();}image="";audio="";','if(!image.isEmpty()&&(original==null||!image.equals(original.image)))new File(image).delete();if(!audio.isEmpty()&&(original==null||!audio.equals(original.audio)))new File(audio).delete();}image="";audio="";original=null;'),
('String[] choices={"Assistant (device TTS)","Strict","Imported audio"};','String[] choices={"Assistant (calm)","Strict (commanding)","Imported audio"};'),
('audioLabel=label("No audio attached",13,MUTED);','label("Assistant: calm and clear. Strict: deep voice, alert tone and firm wording.",13,MUTED);button("Preview selected voice",this::previewVoice);audioLabel=label("No audio attached",13,MUTED);'),
('if(!image.isEmpty())new File(image).delete();image=path;','if(!image.isEmpty()&&(original==null||!image.equals(original.image)))new File(image).delete();image=path;'),
('if(!audio.isEmpty())new File(audio).delete();audio=path;','if(!audio.isEmpty()&&(original==null||!audio.equals(original.audio)))new File(audio).delete();audio=path;'),
('private void save(){','''private String mode(){return voice.getSelectedItemPosition()==1?"Strict":voice.getSelectedItemPosition()==2?"Imported audio":"Assistant";}
 private void previewVoice(){
  String m=mode();if(m.equals("Imported audio")&&audio.isEmpty()){toast("Attach an audio file first.");return;}
  String text=message.getText().toString().trim();if(text.isEmpty())text="Your scheduled task is ready. It is time to get to work.";
  startForegroundService(new Intent(this,VoiceService.class).putExtra("preview",true).putExtra("message",text).putExtra("voice",m).putExtra("audio",audio));
 }
 private void editReminder(Store.Item i){
  editor(null);original=i;currentId=i.id;title.setText(i.title);message.setText(i.message);
  when=Math.max(i.when,System.currentTimeMillis()+60000L);date.setText(format(when));
  image=i.image;audio=i.audio;
  if(!image.isEmpty()){preview.setImageBitmap(bitmap(image));preview.setVisibility(View.VISIBLE);}
  if(!audio.isEmpty())audioLabel.setText("Custom audio attached");
  voice.setSelection(i.voice.startsWith("Strict")?1:i.voice.equals("Imported audio")?2:0);
 }
 private void save(){'''),
('String mode=voice.getSelectedItem().toString();','String mode=mode();'),
('i.id=Store.nextId(this);','i.id=original==null?Store.nextId(this):original.id;'),
('try{Store.save(this,i);Alarms.schedule(this,i);editing=false;image="";audio="";home();toast("Reminder scheduled.");}','try{Store.save(this,i);Alarms.schedule(this,i);getSystemService(NotificationManager.class).cancel(i.id);if(original!=null){if(!original.image.isEmpty()&&!original.image.equals(image))new File(original.image).delete();if(!original.audio.isEmpty()&&!original.audio.equals(audio))new File(original.audio).delete();}editing=false;image="";audio="";home();toast("Reminder scheduled.");}'),
('label("Voice: "+i.voice,14,MUTED);','label("Voice: "+i.voice,14,MUTED);button("Edit reminder",()->editReminder(i));'),
('label("A U R A",28,ACCENT);','label("A U R A",28,ACCENT);label("VERSION 0.3",10,MUTED);')
])
patch(j/"VoiceService.java",[
('import java.util.Locale;','import java.util.Locale;\\nimport java.util.ArrayList;\\nimport java.util.Comparator;\\nimport org.json.JSONObject;'.replace("\\n","\n")),
('private MediaPlayer player;','private MediaPlayer player; private ToneGenerator tone;'),
('Store.Item item=Store.get(this,id);','Store.Item found=Store.get(this,id);if(intent!=null&&intent.getBooleanExtra("preview",false)){found=new Store.Item(new JSONObject());found.title="Voice preview";found.message=intent.getStringExtra("message");found.voice=intent.getStringExtra("voice");found.audio=intent.getStringExtra("audio");}final Store.Item item=found;'),
('android.R.drawable.ic_lock_idle_alarm','R.drawable.ic_aura_notification'),
('boolean strict=item.voice.equals("Strict");tts.setPitch(strict?.8f:1.1f);tts.setSpeechRate(strict?.90f:.96f);','''boolean strict=item.voice.startsWith("Strict");
 if(strict){try{Voice base=tts.getVoice();ArrayList<Voice> voices=new ArrayList<>(tts.getVoices());voices.sort(Comparator.comparing(Voice::getName));for(Voice v:voices){if(base!=null&&!v.equals(base)&&!v.isNetworkConnectionRequired()&&v.getLocale().equals(base.getLocale())){if(tts.setVoice(v)==TextToSpeech.SUCCESS)break;}}}catch(Exception ignored){}}
 tts.setPitch(strict?0.65f:1.18f);tts.setSpeechRate(strict?0.80f:1.02f);'''),
('if(tts.speak(item.message,TextToSpeech.QUEUE_FLUSH,null,"aura-"+id)==TextToSpeech.ERROR)finish(startId);','''String text=item.message==null?"":item.message.trim();
 String lower=text.toLowerCase(Locale.ENGLISH);
 final String spoken=strict?((lower.startsWith("attention")?"":"Attention. ")+text+(lower.contains("start now")?"":" Start now.")):((lower.startsWith("hello")?"":"Hello. ")+text);
 Runnable speak=()->{if(active==startId&&tts!=null&&tts.speak(spoken,TextToSpeech.QUEUE_FLUSH,null,"aura-"+id)==TextToSpeech.ERROR)finish(startId);};
 if(strict){try{tone=new ToneGenerator(AudioManager.STREAM_ALARM,85);tone.startTone(ToneGenerator.TONE_PROP_BEEP2,250);}catch(RuntimeException ignored){}handler.postDelayed(speak,350);}else speak.run();'''),
('if(player!=null){player.release();player=null;}}\\n @Override public void onDestroy()'.replace("\\n","\n"),'if(player!=null){player.release();player=null;}if(tone!=null){tone.release();tone=null;}}\n @Override public void onDestroy()')
])
drawable=p/"res/drawable"
drawable.mkdir(exist_ok=True)
(drawable/"ic_aura_notification.xml").write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
 <path android:fillColor="#FFFFFFFF" android:pathData="M12,2A10,10 0,1 0,12 22A10,10 0,1 0,12 2M12,5A7,7 0,1 1,12 19A7,7 0,1 1,12 5M11,7h2v6h-2zM11,15h2v2h-2z"/>
</vector>''')
patch(j/"AlarmReceiver.java",[
('android.R.drawable.ic_lock_idle_alarm','R.drawable.ic_aura_notification'),
('.setContentTitle(i.title).setContentText(i.message)','.setColor(0xff55dde0).setSubText(i.voice.startsWith("Strict")?"Strict reminder":"AURA reminder").setContentTitle(i.title).setContentText(i.message)'),
('.setVisibility(Notification.VISIBILITY_PRIVATE);','.setVisibility(Notification.VISIBILITY_PRIVATE).addAction(new Notification.Action.Builder(0,"Snooze 10m",ReminderActionReceiver.pending(c,"snooze",id)).build()).addAction(new Notification.Action.Builder(0,"Done",ReminderActionReceiver.pending(c,"done",id)).build());')
])
(j/"ReminderActionReceiver.java").write_text('''package com.aura.reminder;
import android.app.*;
import android.content.*;
import android.widget.Toast;
public class ReminderActionReceiver extends BroadcastReceiver {
 static PendingIntent pending(Context c,String action,int id){
  return PendingIntent.getBroadcast(c,id,new Intent(c,ReminderActionReceiver.class).setAction(action).putExtra("id",id),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
 }
 @Override public void onReceive(Context c,Intent intent){
  int id=intent.getIntExtra("id",-1);Store.Item i=Store.get(c,id);
  if(i==null||!"due".equals(i.state))return;
  if("snooze".equals(intent.getAction())){
   if(!Alarms.allowed(c)){Toast.makeText(c,"Enable exact alarms in AURA",Toast.LENGTH_LONG).show();return;}
   i.when=System.currentTimeMillis()+600000L;i.state="pending";
   try{Store.save(c,i);Alarms.schedule(c,i);}catch(SecurityException e){i.state="due";Store.save(c,i);return;}
  }else if("done".equals(intent.getAction())){
   Alarms.cancel(c,id);i.state="done";Store.save(c,i);
  }else return;
  c.getSystemService(NotificationManager.class).cancel(id);
  c.stopService(new Intent(c,VoiceService.class));
 }
}''')
patch(p/"AndroidManifest.xml",[
('<receiver android:name=".AlarmReceiver" android:exported="false"/>','<receiver android:name=".AlarmReceiver" android:exported="false"/><receiver android:name=".ReminderActionReceiver" android:exported="false"/>')
])
print("AURA 0.3 source patch applied")

# Adaptive launcher artwork, kept as scalable Android resources.
(drawable/"ic_aura_launcher_foreground.xml").write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
 <path android:fillColor="#173B4C" android:pathData="M54,25 A29,29 0,1 1,54 83 A29,29 0,1 1,54 25"/>
 <path android:fillColor="#00000000" android:strokeColor="#42A8B7" android:strokeWidth="1.2" android:pathData="M54,23 A31,31 0,1 1,54 85 A31,31 0,1 1,54 23"/>
 <path android:fillColor="#00000000" android:strokeColor="#60F3ED" android:strokeWidth="4" android:strokeLineCap="round" android:strokeLineJoin="round" android:pathData="M38,68 L54,35 L70,68 M44,56 L64,56"/>
 <path android:fillColor="#00000000" android:strokeColor="#D0FFFB" android:strokeWidth="2" android:strokeLineCap="round" android:pathData="M48,72 L48,76 M54,70 L54,78 M60,72 L60,76"/>
 <path android:fillColor="#80FFF5" android:pathData="M76,31 A2,2 0,1 1,76 35 A2,2 0,1 1,76 31"/>
</vector>''')
(drawable/"ic_aura_launcher_background.xml").write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
 <path android:fillColor="#111827" android:pathData="M0,0 L108,0 L108,108 L0,108 Z"/>
</vector>''')
adaptive=p/"res/mipmap-anydpi-v26"
adaptive.mkdir(parents=True,exist_ok=True)
(adaptive/"ic_aura_launcher.xml").write_text('''<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
 <background android:drawable="@drawable/ic_aura_launcher_background"/>
 <foreground android:drawable="@drawable/ic_aura_launcher_foreground"/>
</adaptive-icon>''')
patch(p/"AndroidManifest.xml",[
 ('android:icon="@android:drawable/ic_lock_idle_alarm"','android:icon="@mipmap/ic_aura_launcher" android:roundIcon="@mipmap/ic_aura_launcher"')
])
print("AURA adaptive launcher icon added")

# v0.4: one media playback path, private headset routing, and mute controls.
patch(Path("aura-android/app/build.gradle"),[("versionCode 3; versionName '0.3'","versionCode 4; versionName '0.4'")])
(j/"VoiceService.java").write_text('''package com.aura.reminder;

import android.app.*;
import android.content.*;
import android.media.*;
import android.os.*;
import android.speech.tts.*;
import java.io.File;
import java.util.*;
import org.json.JSONObject;

public class VoiceService extends Service {
 private static int playingId=Integer.MIN_VALUE;
 private final Handler handler=new Handler(Looper.getMainLooper());
 private TextToSpeech tts;
 private MediaPlayer player;
 private File generated;
 private AudioManager audioManager;
 private AudioDeviceCallback devices;
 private BroadcastReceiver noisy;
 private int active;
 private boolean privateOutput, routeConfirmed;
 private static final int FOREGROUND_ID=2000000000;
 private static final AudioAttributes MEDIA=new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build();

 static boolean muted(Context c){return c.getSharedPreferences("aura",0).getBoolean("voice_muted",false);}
 static void setMuted(Context c,boolean value){c.getSharedPreferences("aura",0).edit().putBoolean("voice_muted",value).apply();if(value)c.stopService(new Intent(c,VoiceService.class));}
 static void muteNow(Context c,int id){if(playingId==id)c.stopService(new Intent(c,VoiceService.class));}
 @Override public IBinder onBind(Intent i){return null;}
 private static boolean headphones(AudioDeviceInfo d){
  if(d==null)return false;
  int t=d.getType();
  return t==AudioDeviceInfo.TYPE_WIRED_HEADPHONES||t==AudioDeviceInfo.TYPE_WIRED_HEADSET||t==AudioDeviceInfo.TYPE_USB_HEADSET||t==AudioDeviceInfo.TYPE_BLUETOOTH_A2DP||t==AudioDeviceInfo.TYPE_BLUETOOTH_SCO||t==AudioDeviceInfo.TYPE_HEARING_AID||t==AudioDeviceInfo.TYPE_BLE_HEADSET;
 }
 private AudioDeviceInfo headset(){
  if(audioManager==null)return null;
  AudioDeviceInfo fallback=null;
  for(AudioDeviceInfo d:audioManager.getDevices(AudioManager.GET_DEVICES_OUTPUTS)){
   if(!headphones(d))continue;
   if(d.getType()!=AudioDeviceInfo.TYPE_BLUETOOTH_SCO)return d;
   fallback=d;
  }
  return fallback;
 }
 private void watchOutput(int token){
  devices=new AudioDeviceCallback(){
   @Override public void onAudioDevicesAdded(AudioDeviceInfo[] d){if(active==token&&player!=null&&!privateOutput&&headset()!=null)finish(token);}
   @Override public void onAudioDevicesRemoved(AudioDeviceInfo[] d){if(active==token&&privateOutput&&headset()==null)finish(token);}
  };
  audioManager.registerAudioDeviceCallback(devices,handler);
  noisy=new BroadcastReceiver(){@Override public void onReceive(Context c,Intent i){if(active==token)finish(token);}};
  IntentFilter f=new IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY);
  if(Build.VERSION.SDK_INT>=33)registerReceiver(noisy,f,Context.RECEIVER_NOT_EXPORTED);else registerReceiver(noisy,f);
 }
 @Override public int onStartCommand(Intent intent,int flags,int startId){
  release();active=startId;
  int id=intent==null?-1:intent.getIntExtra("id",-1);
  Store.Item found=Store.get(this,id);
  boolean preview=intent!=null&&intent.getBooleanExtra("preview",false);
  if(preview){found=new Store.Item(new JSONObject());found.title="Voice preview";found.message=intent.getStringExtra("message");found.voice=intent.getStringExtra("voice");found.audio=intent.getStringExtra("audio");}
  final Store.Item item=found;
  playingId=id;
  AlarmReceiver.channels(this);
  Notification.Builder n=new Notification.Builder(this,"playback_v04").setSmallIcon(R.drawable.ic_aura_notification).setColor(0xff55dde0).setContentTitle("AURA • Voice playback").setContentText(item==null?"Reminder":item.title).setOnlyAlertOnce(true).setContentIntent(AlarmReceiver.open(this,id)).addAction(new Notification.Action.Builder(0,"Mute",ReminderActionReceiver.pending(this,"mute",id)).build());
  startForeground(FOREGROUND_ID,n.build());
  if(item==null||muted(this)){finish(startId);return START_NOT_STICKY;}
  audioManager=getSystemService(AudioManager.class);
  privateOutput=headset()!=null;
  try{watchOutput(startId);}catch(RuntimeException e){finish(startId);return START_NOT_STICKY;}
  handler.postDelayed(()->finish(startId),120000);
  if("Imported audio".equals(item.voice)&&item.audio!=null&&!item.audio.isEmpty()){play(item.audio,startId);return START_NOT_STICKY;}
  tts=new TextToSpeech(this,status->handler.post(()->{
   if(active!=startId||tts==null)return;
   if(status!=TextToSpeech.SUCCESS){finish(startId);return;}
   if(tts.setLanguage(Locale.ENGLISH)<0){finish(startId);return;}
   boolean strict=item.voice!=null&&item.voice.startsWith("Strict");
   if(strict){try{Voice base=tts.getVoice();ArrayList<Voice> voices=new ArrayList<>(tts.getVoices());voices.sort(Comparator.comparing(Voice::getName));for(Voice v:voices){if(base!=null&&!v.equals(base)&&!v.isNetworkConnectionRequired()&&v.getLocale().equals(base.getLocale())){if(tts.setVoice(v)==TextToSpeech.SUCCESS)break;}}}catch(Exception ignored){}}
   tts.setPitch(strict?0.65f:1.18f);tts.setSpeechRate(strict?0.80f:1.02f);
   String text=item.message==null?"":item.message.trim();
   String lower=text.toLowerCase(Locale.ENGLISH);
   String spoken=strict?((lower.startsWith("attention")?"":"Attention. ")+text+(lower.contains("start now")?"":" Start now.")):((lower.startsWith("hello")?"":"Hello. ")+text);
   if(spoken.length()>TextToSpeech.getMaxSpeechInputLength())spoken=spoken.substring(0,TextToSpeech.getMaxSpeechInputLength());
   try{generated=File.createTempFile("aura_voice_",".wav",getCacheDir());}catch(Exception e){finish(startId);return;}
   final File file=generated;
   tts.setOnUtteranceProgressListener(new UtteranceProgressListener(){
    public void onStart(String u){}
    public void onDone(String u){handler.post(()->{if(active==startId&&generated==file)play(file.getAbsolutePath(),startId);});}
    public void onError(String u){handler.post(()->finish(startId));}
   });
   if(tts.synthesizeToFile(spoken,new Bundle(),file,"aura-"+startId)==TextToSpeech.ERROR)finish(startId);
  }));
  return START_NOT_STICKY;
 }
 private void play(String path,int token){
  if(active!=token||muted(this)){finish(token);return;}
  try{
   AudioDeviceInfo target=headset();
   if(privateOutput&&target==null){finish(token);return;}
   privateOutput=target!=null;
   if(privateOutput&&Build.VERSION.SDK_INT<28){finish(token);return;}
   player=new MediaPlayer();player.setAudioAttributes(MEDIA);
   player.setDataSource(path);
   if(privateOutput){
    if(!player.setPreferredDevice(target)){finish(token);return;}
    player.setVolume(0f,0f);
    player.addOnRoutingChangedListener(r->{if(active==token&&routeConfirmed&&player!=null&&!headphones(player.getRoutedDevice()))finish(token);},handler);
   }
   player.setOnCompletionListener(p->finish(token));
   player.setOnErrorListener((p,w,e)->{finish(token);return true;});
   player.setOnPreparedListener(p->{
    if(active!=token||player!=p)return;
    try{
     if(muted(this)||(!privateOutput&&headset()!=null)){finish(token);return;}
     p.start();
     if(privateOutput)confirmRoute(p,token,0);
    }catch(RuntimeException e){finish(token);}
   });
   player.prepareAsync();
  }catch(Exception e){finish(token);}
 }
 private void confirmRoute(MediaPlayer p,int token,int attempts){
  if(active!=token||player!=p)return;
  try{
   if(headphones(p.getRoutedDevice())){
    routeConfirmed=true;
    p.setOnSeekCompleteListener(mp->{if(active==token&&player==mp){if(headphones(mp.getRoutedDevice())&&!muted(this))mp.setVolume(1f,1f);else finish(token);}});
    p.seekTo(0);
   }else if(attempts<12&&headset()!=null)handler.postDelayed(()->confirmRoute(p,token,attempts+1),100);
   else finish(token);
  }catch(RuntimeException e){finish(token);}
 }
 private void finish(int token){if(active==token){release();stopForeground(STOP_FOREGROUND_REMOVE);stopSelf(token);}}
 private void release(){
  active=0;playingId=Integer.MIN_VALUE;routeConfirmed=false;privateOutput=false;
  handler.removeCallbacksAndMessages(null);
  if(tts!=null){tts.stop();tts.shutdown();tts=null;}
  if(player!=null){player.release();player=null;}
  if(generated!=null){generated.delete();generated=null;}
  if(devices!=null&&audioManager!=null){try{audioManager.unregisterAudioDeviceCallback(devices);}catch(RuntimeException ignored){}devices=null;}
  if(noisy!=null){try{unregisterReceiver(noisy);}catch(RuntimeException ignored){}noisy=null;}
 }
 @Override public void onDestroy(){release();super.onDestroy();}
}
''')
patch(j/"AlarmReceiver.java",[
 ('"reminders"','"reminders_v04"'),
 ('"reminders"','"reminders_v04"'),
 ('n.createNotificationChannel(new NotificationChannel("playback","Voice playback",NotificationManager.IMPORTANCE_LOW));','NotificationChannel playback=new NotificationChannel("playback_v04","Voice playback",NotificationManager.IMPORTANCE_LOW);playback.setSound(null,null);playback.enableVibration(false);n.createNotificationChannel(playback);'),
 ('.addAction(new Notification.Action.Builder(0,"Snooze 10m"','.addAction(new Notification.Action.Builder(0,"Mute",ReminderActionReceiver.pending(c,"mute",id)).build()).addAction(new Notification.Action.Builder(0,"Snooze 10m"'),
 ('try{c.startForegroundService(new Intent(c,VoiceService.class).putExtra("id",id));}','try{if(!VoiceService.muted(c))c.startForegroundService(new Intent(c,VoiceService.class).putExtra("id",id));}')
])
patch(j/"ReminderActionReceiver.java",[
 ('int id=intent.getIntExtra("id",-1);Store.Item i=Store.get(c,id);','int id=intent.getIntExtra("id",-1);if("mute".equals(intent.getAction())){VoiceService.muteNow(c,id);return;}Store.Item i=Store.get(c,id);')
])
patch(j/"MainActivity.java",[
 ('label("VERSION 0.3",10,MUTED);','label("VERSION 0.4",10,MUTED);'),
 ('primary("+ Create reminder",()->editor(null));','primary("+ Create reminder",()->editor(null));button(VoiceService.muted(this)?"Unmute voice reminders":"Mute all voice reminders",()->{VoiceService.setMuted(this,!VoiceService.muted(this));home();});'),
 ('button("Preview selected voice",this::previewVoice);','button("Preview selected voice",this::previewVoice);button("Mute playback",()->stopService(new Intent(this,VoiceService.class)));'),
 ('String m=mode();if(m.equals("Imported audio")','if(VoiceService.muted(this)){toast("Voice reminders are muted. Unmute on the home screen.");return;}String m=mode();if(m.equals("Imported audio")'),
 ('button("Play voice now",()->startForegroundService(new Intent(this,VoiceService.class).putExtra("id",id)));','button("Play voice now",()->{if(VoiceService.muted(this)){toast("Voice reminders are muted. Unmute on the home screen.");return;}startForegroundService(new Intent(this,VoiceService.class).putExtra("id",id));});button("Mute playback",()->VoiceService.muteNow(this,id));'),
 ('Strict: deep voice, alert tone and firm wording.','Strict: deep voice and firm wording.')
])
print("AURA 0.4 media routing and mute controls applied")
