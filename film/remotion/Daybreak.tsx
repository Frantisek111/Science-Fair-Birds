import {AbsoluteFill, Composition, Folder, OffthreadVideo, registerRoot, staticFile} from 'remotion';

// Keep full frames and use the exact media primitives in EveryInc's lockfile.
const Clip: React.FC<{file: string}> = ({file}) => (
  <OffthreadVideo
    src={staticFile(file)}
    name={file}
    style={{width: '100%', height: '100%', objectFit: 'contain'}}
  />
);

const Compare: React.FC<{portrait: boolean}> = ({portrait}) => {
  const suffix = portrait ? '-portrait.mp4' : '.mp4';
  const size = portrait ? {width: 720, height: 1280} : {width: 1280, height: 720};
  return (
    <AbsoluteFill style={{flexDirection: portrait ? 'row' : 'column'}}>
      <OffthreadVideo name="A · Impact" src={staticFile('impact' + suffix)}
        style={{...size, objectFit: 'contain'}} />
      <OffthreadVideo name="B · Matchcut" src={staticFile('matchcut' + suffix)}
        style={{...size, objectFit: 'contain'}} muted />
      <OffthreadVideo name="C · Ink" src={staticFile('ink' + suffix)}
        style={{...size, objectFit: 'contain'}} muted />
    </AbsoluteFill>
  );
};

const Daybreak = () => (
  <>
    <Composition id="Compare-Phone" component={Compare} defaultProps={{portrait: true}}
      width={2160} height={1280} fps={30} durationInFrames={240} />
    <Composition id="Compare-Wide" component={Compare} defaultProps={{portrait: false}}
      width={1280} height={2160} fps={30} durationInFrames={240} />
    <Folder name="Widescreen">
      <Composition id="A-Impact" component={Clip} defaultProps={{file: 'impact.mp4'}}
        width={1280} height={720} fps={30} durationInFrames={240} />
      <Composition id="B-Matchcut" component={Clip} defaultProps={{file: 'matchcut.mp4'}}
        width={1280} height={720} fps={30} durationInFrames={240} />
      <Composition id="C-Ink" component={Clip} defaultProps={{file: 'ink.mp4'}}
        width={1280} height={720} fps={30} durationInFrames={240} />
    </Folder>
    <Folder name="Portrait">
      <Composition id="A-Impact-Phone" component={Clip} defaultProps={{file: 'impact-portrait.mp4'}}
        width={720} height={1280} fps={30} durationInFrames={240} />
      <Composition id="B-Matchcut-Phone" component={Clip} defaultProps={{file: 'matchcut-portrait.mp4'}}
        width={720} height={1280} fps={30} durationInFrames={240} />
      <Composition id="C-Ink-Phone" component={Clip} defaultProps={{file: 'ink-portrait.mp4'}}
        width={720} height={1280} fps={30} durationInFrames={240} />
    </Folder>
  </>
);

registerRoot(Daybreak);
