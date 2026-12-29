import {AbsoluteFill, Composition, Folder, OffthreadVideo, registerRoot, staticFile} from 'remotion';

const capture = {id: 'D-Capture', file: 'capture'};
const edits = [
  {id: 'A-Impact', file: 'impact'},
  {id: 'B-Matchcut', file: 'matchcut'},
  {id: 'C-Ink', file: 'ink'},
  capture,
];
const birds = [{id: 'Robin', file: 'robin'}, capture];

// Keep full frames and use the exact media primitives in EveryInc's lockfile.
const Clip: React.FC<{file: string}> = ({file}) => (
  <OffthreadVideo
    src={staticFile(file)}
    name={file}
    style={{width: '100%', height: '100%', objectFit: 'contain'}}
  />
);

const Compare: React.FC<{portrait: boolean; pair?: boolean}> = ({portrait, pair = false}) => {
  const suffix = portrait ? '-portrait.mp4' : '.mp4';
  const size = portrait ? {width: 720, height: 1280} : {width: 1280, height: 720};
  // Stack wide frames. Place tall frames side by side. Keep the original
  // four-up views stable and give each comparison a single audio source.
  const columns = pair && !portrait ? '1fr' : '1fr 1fr';
  const rows = pair && portrait ? '1fr' : '1fr 1fr';
  return (
    <AbsoluteFill style={{display: 'grid', gridTemplateColumns: columns, gridTemplateRows: rows}}>
      {(pair ? birds : edits).map(({id, file}, index) => (
        <div key={id} style={{...size, position: 'relative'}}>
          <OffthreadVideo name={id} src={staticFile(file + suffix)}
            style={{...size, objectFit: 'contain'}} muted={index !== 0} />
        </div>
      ))}
    </AbsoluteFill>
  );
};

const Daybreak = () => (
  <>
    <Composition id="Robin" component={Clip} defaultProps={{file: 'robin.mp4'}}
      width={1280} height={720} fps={30} durationInFrames={240} />
    <Composition id="Robin-Phone" component={Clip} defaultProps={{file: 'robin-portrait.mp4'}}
      width={720} height={1280} fps={30} durationInFrames={240} />
    <Composition id="Birds-Wide" component={Compare} defaultProps={{portrait: false, pair: true}}
      width={1280} height={1440} fps={30} durationInFrames={240} />
    <Composition id="Birds-Phone" component={Compare} defaultProps={{portrait: true, pair: true}}
      width={1440} height={1280} fps={30} durationInFrames={240} />
    <Composition id="Compare-Phone" component={Compare} defaultProps={{portrait: true}}
      width={1440} height={2560} fps={30} durationInFrames={240} />
    <Composition id="Compare-Wide" component={Compare} defaultProps={{portrait: false}}
      width={2560} height={1440} fps={30} durationInFrames={240} />
    <Folder name="Widescreen">
      {edits.map(({id, file}) => (
        <Composition key={id} id={id} component={Clip} defaultProps={{file: file + '.mp4'}}
          width={1280} height={720} fps={30} durationInFrames={240} />
      ))}
    </Folder>
    <Folder name="Portrait">
      {edits.map(({id, file}) => (
        <Composition key={id} id={id + '-Phone'} component={Clip}
          defaultProps={{file: file + '-portrait.mp4'}}
          width={720} height={1280} fps={30} durationInFrames={240} />
      ))}
    </Folder>
  </>
);

registerRoot(Daybreak);
