import NavMenu from './NavMenu';
import BackButton from '../ui/BackButton';
import MobileNavTrigger from './MobileNavTrigger';

interface TopHeaderProps {
	menuItems?: string[];
	onSetId?: (id: number) => void;
	id?: number;
	title?: string;
	isSettings?: boolean;
}

function TopHeader({ menuItems, onSetId, id, title, isSettings = false }: TopHeaderProps)
{
  return (
    <header className="flex bg-light-bg dark:bg-dark-bg sticky top-0 border-b border-rule-light dark:border-rule-dim z-10">
      <nav className="w-full">
        <div className="flex py-3 w-full">
          {title &&
						isSettings ?
            <div className="flex justify-between sm:justify-center items-center w-full px-2 relative">
              <div className='sm:absolute inset-s-3'>
                <BackButton />
              </div>
              <h2 className="h2">{title}</h2>
              <div className='sm:hidden'>
                <MobileNavTrigger />
              </div>
            </div>
            :
            <div className="flex items-center w-full relative">
              <div className='hidden sm:block absolute inset-s-3'>
                <BackButton />
              </div>
              <div className='absolute inset-s-3 sm:hidden'>
                <MobileNavTrigger />
              </div>
              <h2 className="h2 m-auto">{title}</h2>
            </div>
          }
        </div>
        {menuItems && <NavMenu items={menuItems} onSetId={onSetId} id={id} />}
      </nav>
    </header >
  );
}

export default TopHeader;
