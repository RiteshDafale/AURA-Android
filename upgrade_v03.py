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
