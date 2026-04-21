from flask import Flask, render_template
from flask_socketio import SocketIO, emit, join_room, leave_room
import chess
import chess.svg

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app, cors_allowed_origins="*")

games = {}
players_in_room = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/game/<room_code>')
def game(room_code):
    return render_template('game.html', room_code=room_code)

@socketio.on('create_game')
def handle_create_game(data):
    room_code = data['room_code']
    games[room_code] = chess.Board()
    players_in_room[room_code] = 0
    join_room(room_code)
    emit('game_created', {'room_code': room_code}, room=room_code)

@socketio.on('join_game')
def handle_join_game(data):
    room_code = data['room_code']
    if room_code in games:
        join_room(room_code)
        players_in_room[room_code] += 1
        emit('game_joined', {'success': True, 'room_code': room_code}, room=room_code)
        
        if players_in_room[room_code] == 2:
            emit('game_start', {'fen': games[room_code].fen()}, room=room_code)
    else:
        emit('game_joined', {'success': False, 'error': 'Game not found'})

@socketio.on('make_move')
def handle_move(data):
    room_code = data['room_code']
    move_uci = data['move']
    
    if room_code in games:
        board = games[room_code]
        move = chess.Move.from_uci(move_uci)
        
        if move in board.legal_moves:
            board.push(move)
            games[room_code] = board
            
            emit('move_made', {
                'move': move_uci, 
                'fen': board.fen(),
                'checkmate': board.is_checkmate(),
                'check': board.is_check()
            }, room=room_code)

if __name__ == '__main__':
    socketio.run(app, debug=True, port=5000)