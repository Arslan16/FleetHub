import NavigateBar from "../components/NavigateBar";
import { RootWorkFrame } from "../components/workframe/RootWorkFrame";


function AuthorizedMain() {
    return (
        <>
            <NavigateBar />
            <div className="flex mr-10 h-[75vh]">
                <RootWorkFrame/>
            </div>
        </>
    )
}

export default AuthorizedMain;
