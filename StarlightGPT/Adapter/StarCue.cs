using Godot;

namespace StarlightDragon.StarlightDragonCode.Cards;

// Presentation only. Never delay a game command on speech or animation.
internal static class StarCue
{
    static Label? current;
    static ulong lastLine;
    public static void Show(int stars,bool transformed,bool mastered,bool dragon)
    {
        try { Callable.From(()=>Render(stars,transformed,mastered,dragon)).CallDeferred(); }
        catch (Exception e) { GD.PushWarning(e.Message); }
    }

    static void Render(int stars,bool transformed,bool mastered,bool dragon)
    {
        try
        {
            if(Engine.GetMainLoop() is not SceneTree tree || tree.CurrentScene is not {} scene) return;
            if(GodotObject.IsInstanceValid(current)) current!.QueueFree();
            string line=transformed?"星辉，回应我。展翼！":mastered?"这一招，我记住了。":"";
            var label=new Label {
                Text=$"✧ 星辉 {stars}  {(dragon?"龙化中":"")}  {line}",
                MouseFilter=Control.MouseFilterEnum.Ignore, ZIndex=300,
                HorizontalAlignment=HorizontalAlignment.Center
            };
            current=label;
            scene.AddChild(label);
            label.SetAnchorsPreset(Control.LayoutPreset.CenterTop);
            label.Size=new Vector2(600,52);
            label.Position=new Vector2((scene.GetViewport().GetVisibleRect().Size.X-600)/2,96);
            label.AddThemeColorOverride("font_color",new Color("e1d2ff"));
            label.AddThemeColorOverride("font_outline_color",new Color("201c39"));
            label.AddThemeConstantOverride("outline_size",6);
            label.AddThemeFontSizeOverride("font_size",24);
            var tween=label.CreateTween();
            tween.TweenProperty(label,"position:y",80f,0.24);
            tween.TweenInterval(line.Length>0?1.8:0.7);
            tween.TweenProperty(label,"modulate:a",0f,0.26);
            tween.TweenCallback(Callable.From(label.QueueFree));
            if(line.Length==0 || Time.GetTicksMsec()<lastLine+3500 ||
               !ProjectSettings.GetSetting("audio/general/text_to_speech",false).AsBool()) return;
            var voices=DisplayServer.TtsGetVoicesForLanguage("zh");
            if(voices.Length==0 || DisplayServer.TtsIsSpeaking()) return;
            lastLine=Time.GetTicksMsec();
            DisplayServer.TtsSpeak(line,voices[0],75);
        }
        catch(Exception e) { GD.PushWarning(e.Message); }
    }
}
