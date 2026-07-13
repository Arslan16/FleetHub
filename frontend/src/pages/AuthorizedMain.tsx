import { useState } from "react";

import NavigateBar from "../components/NavigateBar";
import SideOptionsList from "../components/SideOptionsList";
import { RootWorkFrame } from "../components/workframe/RootWorkFrame";


function AuthorizedMain() {
    const [page, setPage] = useState("");
    return (
        <>
            <NavigateBar />
            <div className="flex ml-20 mr-20">
                <SideOptionsList setPage={ setPage }/>
                <RootWorkFrame page={ page }/>
            </div>
        </>
    )
}

export default AuthorizedMain;
