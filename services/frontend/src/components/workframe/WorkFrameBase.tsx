function WorkFrameBase ( { children }: React.PropsWithChildren) {
    return (
        <div className="bg-white rounded-2xl ml-10 w-full">
            { children }   
        </div>
    )
}

export default WorkFrameBase;
