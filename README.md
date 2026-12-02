## Current issues is when running:
    <import mgba.core>

---
ModuleNotFoundError                       Traceback (most recent call last)
/tmp/ipykernel_3314/3598631861.py in <cell line: 0>()
      3 import sys
      4 sys.path.insert(0, '/mgba/build/python/lib.linux-x86_64-cpython-312')
----> 5 import mgba.core
      6 print("mgba works!")

/mgba/build/python/lib.linux-x86_64-cpython-312/mgba/__init__.py in <module>
      4 # License, v. 2.0. If a copy of the MPL was not distributed with this
      5 # file, You can obtain one at http://mozilla.org/MPL/2.0/.
----> 6 from ._pylib import ffi, lib  # pylint: disable=no-name-in-module
      7 
      8 

ModuleNotFoundError: No module named 'mgba._pylib'
---
The following message at the pygba repo: 
    "MGBA PACKAGE IS CURRENTLY BROKEN" 
    MGBA is a dependecy for pygba. 
    Pygba is a wrapper for specific gba games, but mgba is the actual emulator it self and issue seems to be that the mgba code cant communicate well with python. It seems to be some binary conversion level bug. 

The real issue is the 'EReaderScanLoadImageA'. Not a python issue but compiled C library gets linked. '_pylib.abi3.so' binary that CFFI generates. 

It comes down to a binding issue. Each solution presented a new wall. 