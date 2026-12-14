from io_local import render,verify
from referentiel import generate,build,export

if __name__ == '__main__':
    generate()
    model=build()
    export(model)
    render(model,dict(name='Registre',domain='Maintenance industrielle',title='Fiabilité du parc',
        accent='#624093',base='#292441',pale='#efe8fc',
        note='Inventaires simulés · Revue locale sans écriture sur les sources',
        logo='<g stroke="#c1b2fa" stroke-width="2.5" fill="none"><path d="M16 3 2 10l14 7 14-7zM2 16l14 7 14-7M2 22l14 7 14-7"/></g>'))
    verify()
