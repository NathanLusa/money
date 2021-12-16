function httpGet(theUrl)
{
    var xmlHttp = new XMLHttpRequest();
    xmlHttp.open( "GET", theUrl, false );
    xmlHttp.send( null );
    return xmlHttp.responseText;
}

function setModalContent(content) {
    document.getElementById('modal').getElementsByClassName('modal-body')[0].innerHTML = content;
}

function loadToModalContent(uri){
    setModalContent(httpGet(uri));
}