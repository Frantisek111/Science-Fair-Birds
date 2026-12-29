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

const isLine = ({id}: {id: string}) => id.startsWith('Line-');
const detail = programme.ranges.filter((entry) => !isLine(entry));
const lines = programme.ranges.filter(isLine);

const composition = ({id, label, first, count}: (typeof programme.ranges)[number]) => (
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
    <Folder name="Detail">{detail.map(composition)}</Folder>
    {lines.length > 0 && <Folder name="Lines">{lines.map(composition)}</Folder>}
  </>
);

registerRoot(Viewer);
