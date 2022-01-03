import os

_prefix = '._'
_path = '../../python'


def remove(path_list):
    _path_list = []
    for path in path_list:
        entries = os.listdir(path)
        for entry in entries:
            path_name = path + '/' + entry
            if os.path.isdir(path_name):
                _path_list.append(path_name)
            elif entry.startswith(_prefix):
                print(f'Removing the file {path_name}')
                os.remove(path_name)

    if len(_path_list) > 0:
        remove(_path_list)


def main():
    remove([_path])


if __name__ == '__main__':
    main()
