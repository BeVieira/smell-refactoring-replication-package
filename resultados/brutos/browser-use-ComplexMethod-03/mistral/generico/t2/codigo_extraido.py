def described(e: BaseException) -> str:
    error_chain = []
    current = e
    while current is not None:
        error_chain.append((type(current).__name__, current))
        current = current.__cause__ or current.__context__

    text = f'{error_chain[-1][0]}: {error_chain[-1][1]}'
    for cause in reversed(error_chain[:-1]):
        if text and text not in f'{cause[0]}: {cause[1]}':
            text += f' ({cause[0]}: {cause[1]})'
    return text
