import { useUser } from "../context/UserContext";


export default function NavigateBar () {
    const { user } = useUser();
    return (
        <>
        <div className="default-background flex flex-row my-15 mx-10 h-13 rounded-xl">
            <div className="font-bold default-text-accent ml-auto pr-30 pt-4">
                { user?.login }
            </div>
        </div>
        </>
    )
}
