import NavigateBar from "../components/NavigateBar";
import SideOptionsList from "../components/SideOptionsList";
import { RootWorkFrame } from "../components/workframe/RootWorkFrame";


function AuthorizedMain() {
    return (
        <>
            <NavigateBar />
            <div className="flex ml-20 mr-20">
                <SideOptionsList/>
                <RootWorkFrame/>
            </div>
        </>
    )
}

export default AuthorizedMain;
