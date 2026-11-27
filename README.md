# httpstatus

Offline HTTP status code and common header reference from the terminal (RFC 9110, WebDAV and widely used extensions). Zero dependencies.

## Install

```bash
pip install .
```

Or run without installing:

```bash
python3 -m httpstatus --help
```

## Usage

### Look up one or more status codes

```bash
httpstatus get 429 308 418
```

### Search status codes by keyword

```bash
httpstatus search redirect
httpstatus search cache
```

### List by class

```bash
httpstatus list --class 4xx
```

### Look up common HTTP headers

```bash
httpstatus header cache-control
httpstatus header --list
```

All commands support `--json`.

## Run tests

```bash
python3 -m unittest discover -s tests
```

## License

MIT
