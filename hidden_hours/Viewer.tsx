import {Composition, Folder, OffthreadVideo, registerRoot, staticFile} from 'remotion';
import {programme} from './Programme';

type Range = {label: string; first: number};

const Player: React.FC<Range> = ({label, first}) => (
  <OffthreadVideo
    src={staticFile('Picture.mp4')}
    name={label}
    trimBefore={first}
    style={{width: '100%', height: '100%', objectFit: 'contain'}}
  />
);

const Viewer = () => (
  <>
    <Composition
      id="The-Hidden-Hours"
      component={Player}
      width={programme.width}
      height={programme.height}
      fps={programme.fps}
      durationInFrames={programme.frames}
      defaultProps={{label: 'Continuous screening', first: 0}}
    />
    <Folder name="Detail">
      {programme.ranges.map(({id, label, first, count}) => (
        <Composition
          key={id}
          id={id}
          component={Player}
          width={programme.width}
          height={programme.height}
          fps={programme.fps}
          durationInFrames={count}
          defaultProps={{label, first}}
        />
      ))}
    </Folder>
  </>
);

registerRoot(Viewer);
