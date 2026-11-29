import codecs
import sys
from os import listdir
from os.path import isfile, join

from ofxparse import OfxParser


def get_ofx_list(path):
    ofx_list = []
    onlyfiles = [f for f in listdir(path) if isfile(
        join(path, f)) and f.endswith('.ofx')]

    for file in onlyfiles:
        with codecs.open(path + file, encoding='ISO-8859-1') as fileobj:
            ofx = OfxParser.parse(fileobj)
        ofx_list.append(ofx)

    return ofx_list


if __name__ == '__main__':
    path = join(sys.argv[1], '')

    ofx_list = get_ofx_list(path)
