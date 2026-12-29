import {AbsoluteFill, Composition, Folder, OffthreadVideo, registerRoot, staticFile} from 'remotion';

const edits = [
  {id: 'A-Impact', file: 'impact'},
  {id: 'B-Matchcut', file: 'matchcut'},
  {id: 'C-Ink', file: 'ink'},
  {id: 'D-Capture', file: 'capture'},
];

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
    <AbsoluteFill style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gridTemplateRows: '1fr 1fr'}}>
      {edits.map(({id, file}, index) => (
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
