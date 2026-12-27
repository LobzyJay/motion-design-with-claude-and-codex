# Lessons

Read this before every new film. Each row is a note that came back, or a fault that cost time, on Ade's own films. Client names are left out on purpose. Add a row after every job: what happened, why, and the rule.

### Notes from review **[Ade]**

| The note | Why it happened | Rule |
|---|---|---|
| "I'm not seeing camera movement" | Stills with a slow zoom | One camera flying through one world |
| "The same transitions everywhere" | One transition reused | A different exit for every shot |
| All of it felt heavy | Solid 3D from start to end | Alternate line drawing and solid 3D |
| Headline and subtitle say the same thing | Title copied from the script | The title adds a fact, the subtitle carries the words |
| Fast lines were missed | Too many facts in one breath | One or two extra words on screen |
| The sky changed too much, twice | A small note answered with a big change | Small note, small change, show both |
| Too brown, too flat | Haze over everything | Less haze, more contrast, a small dark foot |
| Red patches in the windows | Random glow colours | Even, warm window light |
| Hard to read the last card | A pattern behind the text | Plain background behind text |
| Music dips are distracting | Volume and filter automation | Steady music, 7 dB under the voice |
| Music too strong | Big drums and brass | Change the track |
| Same music as the last film | Reused track | New track for every film |
| Wrong building | An older model was rendered | A still of the model approved first |

### Faults in production

| Fault | Cause | Rule |
|---|---|---|
| Re-recording late | A figure had no source | Sources before recording |
| Old frames inside a new film | Test frames left in the folder | `--fresh` after any change |
| Render hangs with several workers | Several tabs in one browser; Chrome stops drawing the hidden ones | One browser for each worker |
| One-frame flash | Too short to notice at playback speed | Run the checker on every export |
| Colours shift slightly in the video | Chrome's JPEG colour read as video colour | Export through `export.py` |
| Effect feels late | The file's start was placed on the picture, not its loudest moment | Tie effects to events |
| Contact details that could differ between films | Details typed by hand each time | One source, checked in every size and film |
| New size needed a rescue | Models and fonts were on a temporary machine | Hand over the working files on the day |
| Peaks slightly above the target | Found only when the finished files were measured | Measure the export, not the mix |
