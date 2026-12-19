import img from './assets/404.png'

export default function Component()
{
    return (
        <div className="bg-light-bg w-full">
            <img src={img} className="m-auto h-screen object-contain" />
        </div>
    );
}