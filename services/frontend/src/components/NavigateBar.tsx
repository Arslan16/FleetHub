import { useUser } from "../context/UserContext";


export default function NavigateBar () {
    const { user } = useUser();
    return (
        <>
        <div className="bg-blue-500 flex flex-row my-15 mx-10 h-13 rounded-xl">
            <div className="font-bold text-white ml-auto pr-30 pt-4">
                { user?.login }
            </div>
        </div>
        </>
    )
}
