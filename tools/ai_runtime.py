"""Allowlisted, host-side AI lifecycle behind the existing filesystem exchange."""
import contextlib
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import time

# This fixed probe executes only in our backend. It never runs source or input commands.
PROBE = r'''
require 'json'
require 'net/http'
processes = Dir.glob('/proc/[0-9]*/stat').filter_map do |path|
  begin
    pid = path.split('/')[2].to_i
    stat = File.read(path).rpartition(') ')[2].split
    command = File.binread("/proc/#{pid}/cmdline").tr("\x00", ' ')
    ruby = File.basename(File.readlink("/proc/#{pid}/exe")).start_with?('ruby')
    job = command[/catalog_management\.rb\s+([0-9a-f]{32})(?:\s|$)/, 1]
    {pid: pid, start: stat[19], job: job, worker: ruby && pid != Process.pid && !command.match?(/\A(?:\S*\/)?puma(?:\s|$)/)}
  rescue SystemCallError
    nil
  end
end
lock = File.open('/app/backend/storage/makedocs/runtime/command.lock', File::RDWR|File::CREAT|File::NOFOLLOW, 0600)
busy = !lock.flock(File::LOCK_EX|File::LOCK_NB)
lock.close
connections = %w[/proc/net/tcp /proc/net/tcp6].sum do |path|
  File.readlines(path).drop(1).count { |line| fields=line.split; fields[2].split(':').last == '2CAA' && fields[3] == '01' }
end
result = {processes: processes, busy: busy, connections: connections}
if ARGV[0] == 'ready'
  begin
    http = Net::HTTP.new('ollama', 11434, nil); http.open_timeout=1; http.read_timeout=2
    version = http.get('/api/version'); tags = http.get('/api/tags')
    models = JSON.parse(tags.body).fetch('models')
    result[:ready] = version.code == '200' && tags.code == '200' && models.any? { |m| m['name'] == ARGV[1] && m['digest'] == ARGV[2] }
  rescue StandardError
    result[:ready] = false
  end
end
puts JSON.generate(result)
'''


class AIRuntime:
    SERVICES = ('ollama', 'research')

    def __init__(self, root, exchange, workspace, writer):
        self.root, self.exchange = Path(root), Path(exchange)
        self.ws, self.write = workspace, writer
        self.path = self.exchange / 'ai-runtime.json'
        self.last_check = 0

    def command(self, args, timeout=15):
        result = subprocess.run(args, cwd=self.root, capture_output=True, text=True, timeout=timeout)
        if result.returncode:
            # Do not persist Compose environment/configuration or credentials.
            raise RuntimeError('AI runtime command failed: ' + ' '.join(args[:3]) + ' (exit ' + str(result.returncode) + ')')
        return result.stdout

    def compose(self, service=None):
        args = ['docker', 'compose']
        if service == 'research':
            files = os.environ.get('COMPOSE_FILE')
            paths = files.split(os.environ.get('COMPOSE_PATH_SEPARATOR', os.pathsep)) if files else ['compose.yaml'] + (['compose.override.yaml'] if (self.root / 'compose.override.yaml').exists() else [])
            research = str(self.root / 'compose.research.yaml')
            if research not in paths and 'compose.research.yaml' not in paths:
                paths.append(research)
            for path in paths:
                args.extend(['-f', path])
        return args

    def container(self, service):
        if service not in self.SERVICES + ('backend',):
            raise ValueError('AI service rejected')
        identifiers = self.command(self.compose(service) + ['ps', '-a', '-q', service]).split()
        if not identifiers:
            return None
        if len(identifiers) != 1 or not re.fullmatch('[0-9a-f]{12,64}', identifiers[0]):
            raise RuntimeError('Ambiguous Compose service')
        record = json.loads(self.command(['docker', 'inspect', identifiers[0]]))[0]
        labels = record.get('Config', {}).get('Labels', {})
        # Compose resolves the project; require its service and working directory too.
        directory = labels.get('com.docker.compose.project.working_dir')
        if labels.get('com.docker.compose.service') != service or not directory or Path(directory).resolve() != self.root.resolve():
            raise RuntimeError('Container outside this Engineering Library checkout')
        return record

    @contextlib.contextmanager
    def locked(self):
        with self.ws.directory(self.exchange) as directory:
            fd = os.open('ai-runtime.lock', os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600, dir_fd=directory)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            os.close(fd)

    def state(self):
        try:
            with self.ws.directory(self.exchange) as directory:
                state = json.loads(self.ws.read(directory, self.path.name, 65536)[0])
            if not isinstance(state, dict) or not isinstance(state.get('owners'), dict):
                raise ValueError('Invalid AI lifecycle state; preserve for recovery')
            return state
        except FileNotFoundError:
            return {'schema': 1, 'owners': {}, 'phase': 'IDLE'}

    def save(self, state, phase, **details):
        state.update(phase=phase, at=time.time(), **details)
        self.write(self.path, state)
        print(json.dumps({'ai_runtime': phase, 'at': state['at'], 'owners': len(state['owners']), **details}), flush=True)

    def snapshot(self):
        backend = self.container('backend')
        if not backend or not backend['State']['Running']:
            return None, {'processes': [], 'busy': False, 'connections': 0}
        identity = backend['Id'] + ':' + backend['State']['StartedAt']
        data = json.loads(self.command(['docker', 'exec', backend['Id'], 'ruby', '-e', PROBE], timeout=10))
        return identity, data

    def retain_owners(self, state, identity, snapshot):
        processes = {(p['pid'], p['start']) for p in snapshot['processes'] if p['worker']}
        state['owners'] = {token: owner for token, owner in state['owners'].items()
                           if owner['backend'] == identity and (owner['pid'], owner['start']) in processes}

    def pending(self, snapshot):
        # Pending catalog workers count only when their real process still exists.
        live = {p['pid']: p.get('job') for p in snapshot['processes'] if p['worker']}
        directory = self.root / 'backend/storage/makedocs/state/management'
        if not directory.exists():
            return False
        with self.ws.directory(directory) as fd:
            for name in os.listdir(fd):
                if not re.fullmatch('[0-9a-f]{32}\\.json', name):
                    continue
                job = json.loads(self.ws.read(fd, name, 2_097_152)[0])
                if job.get('state') in ('queued', 'running') and live.get(job.get('pid')) == name.removesuffix('.json'):
                    return True
        return False

    def busy(self, snapshot):
        return snapshot['busy'] or snapshot['connections'] or self.pending(snapshot)

    def start(self, service):
        if service not in self.SERVICES:
            raise ValueError('AI service rejected')
        record = self.container(service)
        if record:
            # Profiles alone do not override an existing daemon restart policy.
            if record['HostConfig']['RestartPolicy']['Name'] not in ('no', ''):
                self.command(['docker', 'update', '--restart=no', record['Id']])
            if not record['State']['Running']:
                self.command(['docker', 'start', record['Id']], timeout=30)
        else:
            self.command(self.compose(service) + ['up', '-d', '--no-deps', '--no-recreate', '--pull', 'never', service], timeout=45)
        record = self.container(service)
        if not record or not record['State']['Running']:
            raise RuntimeError('AI container failed to start: ' + service)

    def stop_idle(self, state, snapshot):
        if state['owners'] or self.busy(snapshot):
            return False
        self.save(state, 'STOPPING', stopping_at=time.time())
        for service in reversed(self.SERVICES):
            record = self.container(service)
            if record:
                if record['HostConfig']['RestartPolicy']['Name'] not in ('no', ''):
                    self.command(['docker', 'update', '--restart=no', record['Id']])
                if record['State']['Running']:
                    self.command(['docker', 'stop', '--time', '30', record['Id']], timeout=40)
        self.save(state, 'IDLE', stopped_at=time.time())
        return True

    def acquire(self, request):
        if set(request) != {'token', 'pid', 'start', 'model', 'digest', 'research'}:
            raise ValueError('Invalid AI ownership request')
        if not isinstance(request['token'], str) or not re.fullmatch('[0-9a-f]{32}', request['token']):
            raise ValueError('Invalid AI ownership token')
        if type(request['pid']) is not int or request['pid'] <= 1 or not isinstance(request['start'], str) or not request['start'].isdigit() or type(request['research']) is not bool:
            raise ValueError('Invalid AI process identity')
        with self.ws.directory(self.root / 'agent/recovery') as directory:
            model = json.loads(self.ws.read(directory, 'manifest.json', 4_000_000)[0])['model']
        if request['model'] != model['name'] or request['digest'] != model['runtime_digest']:
            raise ValueError('AI runtime requires the configured approved model and digest')
        with self.locked():
            state = self.state()
            identity, snapshot = self.snapshot()
            self.retain_owners(state, identity, snapshot)
            if not any(p['worker'] and p['pid'] == request['pid'] and p['start'] == request['start'] for p in snapshot['processes']):
                raise ValueError('AI owner process is not active in the backend')
            if len(state['owners']) >= 16 and request['token'] not in state['owners']:
                raise RuntimeError('AI ownership limit reached')
            owner = dict(request, backend=identity, acquired_at=time.time())
            previous = state['owners'].get(request['token'])
            if previous and any(previous[key] != owner[key] for key in request):
                raise ValueError('AI ownership token already used')
            state['owners'][request['token']] = previous or owner
            self.save(state, 'STARTING', error=None)
            try:
                self.start('ollama')
                if request['research']:
                    self.start('research')
                deadline = time.monotonic() + 60
                while time.monotonic() < deadline:
                    backend = self.container('backend')
                    if not backend or not backend['State']['Running']:
                        raise RuntimeError('Backend stopped during AI startup')
                    ready = json.loads(self.command(['docker', 'exec', backend['Id'], 'ruby', '-e', PROBE, 'ready', request['model'], request['digest']], timeout=10))
                    research = self.container('research') if request['research'] else None
                    search_ready = not request['research'] or (research and research['State']['Running'] and research['State'].get('Health', {}).get('Status') == 'healthy')
                    if ready.get('ready') and search_ready:
                        self.save(state, 'READY', ready_at=time.time())
                        return {'token': request['token'], 'ready': True}
                    time.sleep(.5)
                raise RuntimeError('AI startup deadline exceeded or configured model unavailable; no downloads attempted')
            except Exception as error:
                state['owners'].pop(request['token'], None)
                self.save(state, 'FAILED', error=str(error))
                # Reconcile after the requester exits; its lock still protects cleanup.
                raise

    def release(self, request):
        if set(request) != {'token', 'pid', 'start'} or not isinstance(request['token'], str) or not re.fullmatch('[0-9a-f]{32}', request['token']):
            raise ValueError('Invalid AI release request')
        with self.locked():
            state = self.state()
            owner = state['owners'].get(request['token'])
            if owner and (owner['pid'], owner['start']) != (request['pid'], request['start']):
                raise ValueError('AI ownership differs from release')
            state['owners'].pop(request['token'], None)
            identity, snapshot = self.snapshot()
            self.retain_owners(state, identity, snapshot)
            self.save(state, 'RELEASED')
            # The caller may still exist while processing its response. The periodic
            # reconciliation stops only after all workers/locks/connections are idle.
            self.stop_idle(state, snapshot)
            return {'released': True}

    def reconcile(self):
        if time.monotonic() - self.last_check < 3:
            return
        self.last_check = time.monotonic()
        with self.locked():
            state = self.state()
            identity, snapshot = self.snapshot()
            before = dict(state['owners'])
            self.retain_owners(state, identity, snapshot)
            if state['owners'] != before:
                self.save(state, 'RECOVERED')
            if not state['owners'] and not self.busy(snapshot):
                if state.get('phase') != 'IDLE' or any((self.container(s) or {}).get('State', {}).get('Running') for s in self.SERVICES):
                    self.stop_idle(state, snapshot)
