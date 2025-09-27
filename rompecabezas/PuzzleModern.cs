using System;
using System.Collections.Generic;
using System.Drawing;
using System.Linq;
using System.Windows.Forms;
using Microsoft.Kinect;

namespace PuzzleModern
{
    public partial class PuzzleModern : Form
    {
        private KinectSensor kinectSensor;
        private Timer kinectTimer;
        private Timer gameTimer;
        private Random random = new Random();
        
        // Game state
        private List<PuzzlePiece> puzzlePieces = new List<PuzzlePiece>();
        private PuzzlePiece selectedPiece = null;
        private bool isDragging = false;
        private bool isPieceGrabbed = false;
        private bool isHandOverPiece = false;
        private bool isPaused = false;
        private Point lastMousePos;
        private Point kinectCursor = Point.Empty;
        private int correctPieces = 0;
        private int timeRemaining = 120; 
        private int gridRows = 3;
        private int gridCols = 3;
        
        // Variables de calibración para mejor mapeo
        private float kinectMinX = -1.0f;
        private float kinectMaxX = 1.0f;
        private float kinectMinY = -1.0f;
        private float kinectMaxY = 1.0f;
        
        // UI Controls
        private Panel gameArea;
        private Panel piecesPanel;
        private Panel puzzleBoard;
        private Label timerLabel;
        private Label progressLabel;
        private Label instructionsLabel;
        private Panel pausePanel;

        public PuzzleModern()
        {
            InitializeComponent();
            InitializeKinect();
            ShowModeSelection();
        }

        private void InitializeComponent()
        {
            this.SuspendLayout();
            this.ClientSize = new Size(1400, 900);
            this.Text = "🧩 Rompecabezas Kinect - Versión Moderna";
            this.StartPosition = FormStartPosition.CenterScreen;
            this.FormBorderStyle = FormBorderStyle.FixedSingle;
            this.MaximizeBox = false;
            this.ResumeLayout(false);
        }

        private void InitializeKinect()
        {
            try
            {
                // Buscar todos los sensores Kinect disponibles
                var sensors = KinectSensor.KinectSensors;
                Console.WriteLine("Sensores Kinect encontrados: " + sensors.Count);
                
                kinectSensor = sensors.FirstOrDefault();
                
                if (kinectSensor != null)
                {
                    Console.WriteLine("Kinect encontrado: " + kinectSensor.UniqueKinectId);
                    
                    // Verificar que el sensor esté conectado
                    if (kinectSensor.Status == KinectStatus.Connected)
                    {
                        Console.WriteLine("Kinect está conectado, inicializando...");
                        
                        // Habilitar el stream de esqueletos con configuración mejorada
                        kinectSensor.SkeletonStream.Enable(new TransformSmoothParameters
                        {
                            Smoothing = 0.5f,
                            Correction = 0.5f,
                            Prediction = 0.5f,
                            JitterRadius = 0.05f,
                            MaxDeviationRadius = 0.04f
                        });
                        
                        // Configurar el evento
                        kinectSensor.SkeletonFrameReady += OnSkeletonFrameReady;
                        
                        // Iniciar el sensor
                        kinectSensor.Start();
                        
                        Console.WriteLine("Kinect iniciado correctamente");
                        
                        // Crear y iniciar el timer
                        kinectTimer = new Timer();
                        kinectTimer.Interval = 50; // 20 FPS
                        kinectTimer.Tick += KinectTimer_Tick;
                        kinectTimer.Start();
                        
                        Console.WriteLine("Timer Kinect iniciado");
                    }
                    else
                    {
                        Console.WriteLine("Kinect no está conectado. Estado: " + kinectSensor.Status);
                        MessageBox.Show("Kinect no está conectado. Estado: " + kinectSensor.Status);
                    }
                }
                else
                {
                    Console.WriteLine("No se encontró ningún sensor Kinect");
                    MessageBox.Show("No se encontró ningún sensor Kinect. Verifica que esté conectado.");
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine("Error inicializando Kinect: " + ex.Message);
                MessageBox.Show("Error inicializando Kinect: " + ex.Message);
            }
        }

        private void ShowModeSelection()
        {
            this.Controls.Clear();
            this.BackColor = Color.FromArgb(20, 25, 35);
            
            // Title with modern styling
            var titleLabel = new Label
            {
                Text = "🧩 PUZZLE KINECT",
                Font = new Font("Segoe UI", 32, FontStyle.Bold),
                ForeColor = Color.FromArgb(100, 200, 255),
                Size = new Size(600, 60),
                Location = new Point(400, 100),
                TextAlign = ContentAlignment.MiddleCenter,
                BackColor = Color.Transparent
            };
            
            // Subtitle
            var subtitleLabel = new Label
            {
                Text = "Selecciona la dificultad del rompecabezas",
                Font = new Font("Segoe UI", 16, FontStyle.Regular),
                ForeColor = Color.FromArgb(180, 180, 180),
                Size = new Size(500, 40),
                Location = new Point(450, 180),
                TextAlign = ContentAlignment.MiddleCenter,
                BackColor = Color.Transparent
            };
            
            // Create modern buttons
            CreateModernButton("FÁCIL", new Point(500, 300), 3, 3, Color.FromArgb(46, 204, 113));
            CreateModernButton("MEDIO", new Point(500, 400), 4, 3, Color.FromArgb(52, 152, 219));
            CreateModernButton("DIFÍCIL", new Point(500, 500), 4, 4, Color.FromArgb(231, 76, 60));
            
            this.Controls.Add(titleLabel);
            this.Controls.Add(subtitleLabel);
        }

        private void CreateModernButton(string text, Point location, int rows, int cols, Color accentColor)
        {
            var button = new Panel
            {
                Size = new Size(300, 60),
                Location = location,
                BackColor = Color.FromArgb(40, 45, 55),
                Cursor = Cursors.Hand
            };
            
            // Add hover effects
            button.MouseEnter += (s, e) => {
                button.BackColor = Color.FromArgb(50, 55, 65);
            };
            button.MouseLeave += (s, e) => {
                button.BackColor = Color.FromArgb(40, 45, 55);
            };
            
            // Custom paint for modern look
            button.Paint += (s, e) => {
                var rect = button.ClientRectangle;
                
                // Shadow
                using (var shadowBrush = new SolidBrush(Color.FromArgb(50, 0, 0, 0)))
                {
                    e.Graphics.FillRectangle(shadowBrush, 3, 3, rect.Width, rect.Height);
                }
                
                // Background
                using (var bgBrush = new SolidBrush(button.BackColor))
                {
                    e.Graphics.FillRectangle(bgBrush, 0, 0, rect.Width, rect.Height);
                }
                
                // Accent line
                using (var accentBrush = new SolidBrush(accentColor))
                {
                    e.Graphics.FillRectangle(accentBrush, 0, 0, 5, rect.Height);
                }
                
                // Text
                using (var font = new Font("Segoe UI", 16, FontStyle.Bold))
                using (var textBrush = new SolidBrush(Color.White))
                {
                    var textSize = e.Graphics.MeasureString(text, font);
                    var textX = (rect.Width - textSize.Width) / 2;
                    var textY = (rect.Height - textSize.Height) / 2;
                    e.Graphics.DrawString(text, font, textBrush, textX, textY);
                }
            };
            
            // Click event
            button.Click += (s, e) => StartPuzzle(rows, cols);
            this.Controls.Add(button);
        }

        private void StartPuzzle(int rows, int cols)
        {
            gridRows = rows;
            gridCols = cols;
            correctPieces = 0;
            timeRemaining = 120;
            
            // Calibrar el Kinect al iniciar el juego
            CalibrateKinect();
            
            if (!LoadRandomImage())
            {
                MessageBox.Show("No se encontraron imágenes en la carpeta.");
                return;
            }
            
            CreateModernGameLayout();
            GeneratePieces();
            PlacePieces();
            StartGameTimer();
        }
        
        private void CalibrateKinect()
        {
            // Función de calibración automática para movimiento HORIZONTAL y VERTICAL
            Console.WriteLine("Calibrando Kinect...");
            
            // Rango amplio para detectar movimiento en ambas direcciones
            kinectMinX = -1.0f;  // Rango amplio para movimiento horizontal
            kinectMaxX = 1.0f;   // Rango amplio para movimiento horizontal
            kinectMinY = -1.2f;  // Rango amplio para movimiento vertical
            kinectMaxY = 1.0f;   // Rango amplio para movimiento vertical
            
            Console.WriteLine("Calibración: X(" + kinectMinX + " a " + kinectMaxX + "), Y(" + kinectMinY + " a " + kinectMaxY + ")");
        }

        private void CreateModernGameLayout()
        {
            this.Controls.Clear();
            this.BackColor = Color.FromArgb(15, 20, 30);
            
            // Create floating header with glass effect
            var headerPanel = new Panel
            {
                Height = 80,
                Dock = DockStyle.Top,
                BackColor = Color.FromArgb(25, 30, 40)
            };
            
            headerPanel.Paint += (s, e) => {
                var rect = headerPanel.ClientRectangle;
                
                // Glass effect
                using (var brush = new System.Drawing.Drawing2D.LinearGradientBrush(
                    rect,
                    Color.FromArgb(60, 70, 80),
                    Color.FromArgb(20, 25, 35),
                    System.Drawing.Drawing2D.LinearGradientMode.Vertical))
                {
                    e.Graphics.FillRectangle(brush, rect);
                }
                
                // Subtle border
                using (var pen = new Pen(Color.FromArgb(80, 90, 100), 1))
                {
                    e.Graphics.DrawLine(pen, 0, rect.Height - 1, rect.Width, rect.Height - 1);
                }
            };

            // Modern floating cards for stats
            CreateFloatingCard("⏰", "2:00", new Point(30, 10), Color.FromArgb(46, 204, 113));
            CreateFloatingCard("🧩", "0/" + (gridRows * gridCols), new Point(250, 10), Color.FromArgb(52, 152, 219));
            CreateFloatingCard("🎮", "Pasa la mano sobre las piezas", new Point(470, 10), Color.FromArgb(155, 89, 182));
            
            // Kinect status card
            var kinectStatus = kinectSensor != null && kinectSensor.Status == KinectStatus.Connected ? "✅ Kinect Activo" : "❌ Kinect Desconectado";
            CreateFloatingCard("🎯", kinectStatus, new Point(690, 10), Color.FromArgb(255, 159, 67));

            // Main game area with dark theme
            gameArea = new Panel
            {
                Dock = DockStyle.Fill,
                BackColor = Color.FromArgb(20, 25, 35),
                Padding = new Padding(30)
            };
            gameArea.Paint += GameArea_Paint;

            // Puzzle board - CENTRADO
            puzzleBoard = new Panel
            {
                Size = new Size(600, 600),
                Location = new Point((gameArea.Width - 600) / 2, (gameArea.Height - 600) / 2), // Centrado
                BackColor = Color.Transparent,
                BorderStyle = BorderStyle.FixedSingle
            };

            piecesPanel = gameArea;

            this.Controls.Add(headerPanel);
            this.Controls.Add(gameArea);
            gameArea.Controls.Add(puzzleBoard);
        }

        private void CreateFloatingCard(string icon, string text, Point location, Color accentColor)
        {
            var card = new Panel
            {
                Size = new Size(200, 50),
                Location = location,
                BackColor = Color.FromArgb(35, 40, 50)
            };
            
            card.Paint += (s, e) => {
                var rect = card.ClientRectangle;
                
                // Floating shadow
                using (var shadowBrush = new SolidBrush(Color.FromArgb(40, 0, 0, 0)))
                {
                    e.Graphics.FillRectangle(shadowBrush, 2, 2, rect.Width, rect.Height);
                }
                
                // Card background
                using (var bgBrush = new SolidBrush(card.BackColor))
                {
                    e.Graphics.FillRectangle(bgBrush, 0, 0, rect.Width, rect.Height);
                }
                
                // Accent line
                using (var accentBrush = new SolidBrush(accentColor))
                {
                    e.Graphics.FillRectangle(accentBrush, 0, 0, 4, rect.Height);
                }
                
                // Icon and text
                using (var iconFont = new Font("Segoe UI", 16, FontStyle.Bold))
                using (var textFont = new Font("Segoe UI", 12, FontStyle.Regular))
                using (var textBrush = new SolidBrush(Color.White))
                {
                    e.Graphics.DrawString(icon, iconFont, textBrush, 8, 8);
                    e.Graphics.DrawString(text, textFont, textBrush, 35, 15);
                }
            };
            
            this.Controls.Add(card);
            
            // Store reference for updates
            if (text.Contains("2:00")) 
            {
                timerLabel = new Label 
                { 
                    Text = text,
                    Font = new Font("Segoe UI", 12, FontStyle.Regular),
                    ForeColor = Color.White,
                    Location = new Point(35, 15),
                    Size = new Size(160, 20),
                    BackColor = Color.Transparent
                };
                card.Controls.Add(timerLabel);
            }
            if (text.Contains("/")) 
            {
                progressLabel = new Label 
                { 
                    Text = text,
                    Font = new Font("Segoe UI", 12, FontStyle.Regular),
                    ForeColor = Color.White,
                    Location = new Point(35, 15),
                    Size = new Size(160, 20),
                    BackColor = Color.Transparent
                };
                card.Controls.Add(progressLabel);
            }
        }

        private void GameArea_Paint(object sender, PaintEventArgs e)
        {
            var panel = sender as Panel;
            var rect = panel.ClientRectangle;
            
            // Dark gradient background
            using (var brush = new System.Drawing.Drawing2D.LinearGradientBrush(
                rect,
                Color.FromArgb(25, 30, 40),
                Color.FromArgb(15, 20, 30),
                System.Drawing.Drawing2D.LinearGradientMode.Vertical))
            {
                e.Graphics.FillRectangle(brush, rect);
            }
            
            // Draw puzzle area with modern styling
            var originalImage = this.Tag as Image;
            if (originalImage != null)
            {
                var pieceWidth = originalImage.Width / gridCols;
                var pieceHeight = originalImage.Height / gridRows;
                
                var puzzleArea = new Rectangle(50, 50, gridCols * pieceWidth, gridRows * pieceHeight);
                
                // Glow effect
                for (int i = 0; i < 5; i++)
                {
                    var alpha = 30 - (i * 5);
                    var size = 10 + (i * 2);
                    using (var glowBrush = new SolidBrush(Color.FromArgb(alpha, 100, 200, 255)))
                    {
                        var glowRect = new Rectangle(
                            puzzleArea.X - size, puzzleArea.Y - size,
                            puzzleArea.Width + size * 2, puzzleArea.Height + size * 2);
                        e.Graphics.FillRectangle(glowBrush, glowRect);
                    }
                }
                
                // Main border
                using (var borderPen = new Pen(Color.FromArgb(100, 200, 255), 3))
                {
                    e.Graphics.DrawRectangle(borderPen, puzzleArea);
                }
                
                // Draw slot numbers with modern styling
                using (var font = new Font("Segoe UI", 10, FontStyle.Bold))
                {
                    for (int row = 0; row < gridRows; row++)
                    {
                        for (int col = 0; col < gridCols; col++)
                        {
                            var slotNumber = (row * gridCols) + col + 1;
                            var isOccupied = puzzlePieces.Any(p => p.IsPlaced && p.OriginalRow == row && p.OriginalCol == col);
                            
                            if (!isOccupied)
                            {
                                var x = 50 + (col * pieceWidth) + (pieceWidth / 2) - 15;
                                var y = 50 + (row * pieceHeight) + (pieceHeight / 2) - 15;
                                
                                // Modern number background
                                using (var bgBrush = new SolidBrush(Color.FromArgb(200, 100, 200, 255)))
                                {
                                    e.Graphics.FillEllipse(bgBrush, x - 15, y - 15, 30, 30);
                                }
                                
                                using (var textBrush = new SolidBrush(Color.White))
                                {
                                    e.Graphics.DrawString(slotNumber.ToString(), font, textBrush, x - 8, y - 8);
                                }
                            }
                        }
                    }
                }
            }
            
            // Draw enhanced Kinect cursor for maximum fluidity (no importa usar más RAM)
            if (kinectCursor != Point.Empty)
            {
                var cursorColor = isPieceGrabbed ? Color.FromArgb(52, 152, 219) : 
                                (isHandOverPiece ? Color.FromArgb(231, 76, 60) : Color.FromArgb(46, 204, 113));
                
                // Cursor más grande y visible para mejor seguimiento
                using (var brush = new SolidBrush(cursorColor))
                {
                    // Cursor principal más grande
                    e.Graphics.FillEllipse(brush, kinectCursor.X - 12, kinectCursor.Y - 12, 24, 24);
                }
                
                // Anillo exterior para mejor visibilidad
                using (var ringPen = new Pen(Color.White, 2))
                {
                    e.Graphics.DrawEllipse(ringPen, kinectCursor.X - 12, kinectCursor.Y - 12, 24, 24);
                }
                
                // Centro blanco más grande
                using (var centerBrush = new SolidBrush(Color.White))
                {
                    e.Graphics.FillEllipse(centerBrush, kinectCursor.X - 4, kinectCursor.Y - 4, 8, 8);
                }
                
                // Cruz para mejor precisión
                using (var crossPen = new Pen(Color.White, 2))
                {
                    e.Graphics.DrawLine(crossPen, kinectCursor.X - 8, kinectCursor.Y, kinectCursor.X + 8, kinectCursor.Y);
                    e.Graphics.DrawLine(crossPen, kinectCursor.X, kinectCursor.Y - 8, kinectCursor.X, kinectCursor.Y + 8);
                }
                
                // Status text con fondo para mejor visibilidad
                var statusText = isPieceGrabbed ? "AGARRADO" : 
                               (isHandOverPiece ? "SOBRE PIEZA" : "MANO");
                
                using (var font = new Font("Arial", 8, FontStyle.Bold))
                using (var textBrush = new SolidBrush(Color.White))
                {
                    var textSize = e.Graphics.MeasureString(statusText, font);
                    var textRect = new RectangleF(
                        kinectCursor.X - textSize.Width/2 - 4,
                        kinectCursor.Y + 16,
                        textSize.Width + 8,
                        textSize.Height + 4
                    );
                    
                    // Fondo semi-transparente para el texto
                    using (var bgBrush = new SolidBrush(Color.FromArgb(180, 0, 0, 0)))
                    {
                        e.Graphics.FillRectangle(bgBrush, textRect);
                    }
                    
                    e.Graphics.DrawString(statusText, font, textBrush, 
                        kinectCursor.X - textSize.Width/2, kinectCursor.Y + 18);
                }
            }
        }

        private bool LoadRandomImage()
        {
            try
            {
                var imagesFolder = @"C:\Users\angel\Downloads\FONDOS";
                var imageFiles = System.IO.Directory.GetFiles(imagesFolder, "*.jpg")
                    .Concat(System.IO.Directory.GetFiles(imagesFolder, "*.png"))
                    .Concat(System.IO.Directory.GetFiles(imagesFolder, "*.bmp"))
                    .ToArray();
                
                if (imageFiles.Length == 0) return false;
                
                var randomImage = imageFiles[random.Next(imageFiles.Length)];
                var originalImage = Image.FromFile(randomImage);
                
                // Resize image to optimal size
                var maxSize = 600;
                var ratio = Math.Min((double)maxSize / originalImage.Width, (double)maxSize / originalImage.Height);
                var newWidth = (int)(originalImage.Width * ratio);
                var newHeight = (int)(originalImage.Height * ratio);
                
                var resizedImage = new Bitmap(newWidth, newHeight);
                using (var g = Graphics.FromImage(resizedImage))
                {
                    g.DrawImage(originalImage, 0, 0, newWidth, newHeight);
                }
                
                this.Tag = resizedImage;
                return true;
            }
            catch
            {
                return false;
            }
        }

        private void GeneratePieces()
        {
            puzzlePieces = new List<PuzzlePiece>();
            var originalImage = this.Tag as Image;
            
            var pieceWidth = originalImage.Width / gridCols;
            var pieceHeight = originalImage.Height / gridRows;

            for (int row = 0; row < gridRows; row++)
            {
                for (int col = 0; col < gridCols; col++)
                {
                    var pieceRect = new Rectangle(col * pieceWidth, row * pieceHeight, pieceWidth, pieceHeight);
                    var pieceBitmap = new Bitmap(pieceWidth, pieceHeight);
                    
                    using (var g = Graphics.FromImage(pieceBitmap))
                    {
                        g.DrawImage(originalImage, 0, 0, pieceRect, GraphicsUnit.Pixel);
                    }

                    var piece = new PuzzlePiece
                    {
                        Image = pieceBitmap,
                        OriginalRow = row,
                        OriginalCol = col,
                        Width = pieceWidth,
                        Height = pieceHeight
                    };

                    // Add modern piece number
                    var pieceNumber = (row * gridCols) + col + 1;
                    using (var g = Graphics.FromImage(pieceBitmap))
                    {
                        // Modern number background
                        using (var bgBrush = new SolidBrush(Color.FromArgb(150, 100, 200, 255)))
                        {
                            g.FillEllipse(bgBrush, 10, 10, 25, 25);
                        }
                        
                        using (var font = new Font("Segoe UI", 10, FontStyle.Bold))
                        using (var textBrush = new SolidBrush(Color.White))
                        {
                            g.DrawString(pieceNumber.ToString(), font, textBrush, 18, 15);
                        }
                    }

                    var pictureBox = new PictureBox
                    {
                        Image = pieceBitmap,
                        Size = new Size(pieceWidth, pieceHeight),
                        SizeMode = PictureBoxSizeMode.StretchImage,
                        BorderStyle = BorderStyle.None
                    };

                    pictureBox.MouseDown += Piece_MouseDown;
                    pictureBox.MouseMove += Piece_MouseMove;
                    pictureBox.MouseUp += Piece_MouseUp;

                    piece.PictureBox = pictureBox;
                    puzzlePieces.Add(piece);
                }
            }
        }

        private void PlacePieces()
        {
            var shuffled = puzzlePieces.OrderBy(x => random.Next()).ToList();
            
            // Colocar piezas en la esquina inferior derecha, organizadas pero revueltas
            var startX = piecesPanel.Width - 400; // Esquina derecha
            var startY = piecesPanel.Height - 300; // Esquina inferior
            
            for (int i = 0; i < shuffled.Count; i++)
            {
                var piece = shuffled[i];
                
                // Organizar en una grilla pequeña pero con offsets aleatorios
                var col = i % 3; // 3 piezas por fila
                var row = i / 3; // Calcular fila
                
                var baseX = startX + (col * 100); // Posición base
                var baseY = startY + (row * 100); // Posición base
                
                // Agregar offset aleatorio para que se vea revuelto
                var offsetX = random.Next(-20, 20);
                var offsetY = random.Next(-20, 20);
                
                var x = baseX + offsetX;
                var y = baseY + offsetY;
                
                // Asegurar que las piezas se mantengan dentro de los límites
                x = Math.Max(50, Math.Min(x, piecesPanel.Width - piece.PictureBox.Width - 50));
                y = Math.Max(50, Math.Min(y, piecesPanel.Height - piece.PictureBox.Height - 50));
                
                piece.PictureBox.Location = new Point(x, y);
                piece.PictureBox.Visible = true; // Asegurar visibilidad
                piece.PictureBox.BringToFront();
                piecesPanel.Controls.Add(piece.PictureBox);
            }
            
            // Forzar refresh para asegurar que todas las piezas sean visibles
            piecesPanel.Refresh();
        }

        private void StartGameTimer()
        {
            gameTimer = new Timer();
            gameTimer.Interval = 1000;
            gameTimer.Tick += GameTimer_Tick;
            gameTimer.Start();
        }

        private void GameTimer_Tick(object sender, EventArgs e)
        {
            if (!isPaused)
            {
                timeRemaining--;
                
                var minutes = timeRemaining / 60;
                var seconds = timeRemaining % 60;
                var timeText = minutes + ":" + seconds.ToString("00");
                
                // Update timer label
                if (timerLabel != null)
                {
                    timerLabel.Text = "⏰ " + timeText;
                    
                    // Change color when time is running out
                    if (timeRemaining <= 30)
                    {
                        timerLabel.ForeColor = Color.FromArgb(255, 100, 100); // Red
                    }
                    else if (timeRemaining <= 60)
                    {
                        timerLabel.ForeColor = Color.FromArgb(255, 200, 100); // Orange
                    }
                    else
                    {
                        timerLabel.ForeColor = Color.White;
                    }
                }
                
                if (timeRemaining <= 0)
                {
                    gameTimer.Stop();
                    MessageBox.Show("⏰ ¡Tiempo agotado! ¡Inténtalo de nuevo!");
                    ShowModeSelection();
                }
            }
        }

        private void Piece_MouseDown(object sender, MouseEventArgs e)
        {
            selectedPiece = puzzlePieces.FirstOrDefault(p => p.PictureBox == sender);
            if (selectedPiece != null)
            {
                isDragging = true;
                lastMousePos = e.Location;
                selectedPiece.PictureBox.BringToFront();
            }
        }

        private void Piece_MouseMove(object sender, MouseEventArgs e)
        {
            if (isDragging && selectedPiece != null)
            {
                var pictureBox = selectedPiece.PictureBox;
                var newLocation = new Point(
                    pictureBox.Location.X + e.X - lastMousePos.X,
                    pictureBox.Location.Y + e.Y - lastMousePos.Y
                );
                pictureBox.Location = newLocation;
            }
        }

        private void Piece_MouseUp(object sender, MouseEventArgs e)
        {
            if (isDragging && selectedPiece != null)
            {
                var correctPosition = GetCorrectPosition(selectedPiece);
                var currentPos = selectedPiece.PictureBox.Location;
                
                var distance = Math.Sqrt(Math.Pow(currentPos.X - correctPosition.X, 2) + Math.Pow(currentPos.Y - correctPosition.Y, 2));
                
                if (distance <= 80) // Aumentado a 80px para pegado más fácil
                {
                    selectedPiece.PictureBox.Location = correctPosition;
                    selectedPiece.IsPlaced = true;
                    correctPieces++;
                    
                    selectedPiece.PictureBox.BackColor = Color.FromArgb(46, 204, 113);
                    selectedPiece.PictureBox.BorderStyle = BorderStyle.FixedSingle;
                    
                    // Hacer la pieza no seleccionable una vez colocada
                    selectedPiece.PictureBox.Enabled = false;
                    
                    // Update progress label
                    if (progressLabel != null)
                    {
                        progressLabel.Text = "🧩 " + correctPieces + "/" + (gridRows * gridCols);
                    }
                    
                    if (correctPieces == puzzlePieces.Count)
                    {
                        gameTimer.Stop();
                        MessageBox.Show("🎉 ¡FELICIDADES! ¡Rompecabezas completado!");
                        ShowModeSelection();
                    }
                }
                
                selectedPiece = null;
                isDragging = false;
            }
        }

        private Point GetCorrectPosition(PuzzlePiece piece)
        {
            var pieceWidth = piece.PictureBox.Width;
            var pieceHeight = piece.PictureBox.Height;
            
            var correctX = 50 + (piece.OriginalCol * pieceWidth);
            var correctY = 50 + (piece.OriginalRow * pieceHeight);
            
            return new Point(correctX, correctY);
        }

        private void OnSkeletonFrameReady(object sender, SkeletonFrameReadyEventArgs e)
        {
            try
            {
                using (var skeletonFrame = e.OpenSkeletonFrame())
                {
                    if (skeletonFrame != null)
                    {
                        var skeletons = new Skeleton[skeletonFrame.SkeletonArrayLength];
                        skeletonFrame.CopySkeletonDataTo(skeletons);
                        
                        // Buscar esqueletos trackeados
                        var trackedSkeleton = skeletons.FirstOrDefault(s => s.TrackingState == SkeletonTrackingState.Tracked);
                        if (trackedSkeleton != null)
                        {
                            // Console.WriteLine("Esqueleto detectado, procesando gestos...");
                            DetectHandGesture(trackedSkeleton);
                        }
                        else
                        {
                            // Si no hay esqueleto trackeado, ocultar cursor
                            kinectCursor = Point.Empty;
                        }
                    }
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine("Error en OnSkeletonFrameReady: " + ex.Message);
            }
        }

        private void DetectHandGesture(Skeleton skeleton)
        {
            var rightHand = skeleton.Joints[JointType.HandRight];
            var rightWrist = skeleton.Joints[JointType.WristRight];
            var rightElbow = skeleton.Joints[JointType.ElbowRight];
            var rightShoulder = skeleton.Joints[JointType.ShoulderRight];
            
            // Usar múltiples puntos del brazo para mejor detección
            bool isArmTracked = (rightHand.TrackingState == JointTrackingState.Tracked) ||
                               (rightWrist.TrackingState == JointTrackingState.Tracked) ||
                               (rightElbow.TrackingState == JointTrackingState.Tracked);
            
            if (isArmTracked)
            {
                // Calcular posición usando el punto más confiable del brazo
                SkeletonPoint armPosition;
                if (rightHand.TrackingState == JointTrackingState.Tracked)
                {
                    armPosition = rightHand.Position;
                }
                else if (rightWrist.TrackingState == JointTrackingState.Tracked)
                {
                    armPosition = rightWrist.Position;
                }
                else
                {
                    armPosition = rightElbow.Position;
                }
                
                // Mapear coordenadas Kinect a pantalla con SÚPER sensibilidad
                // Normalizar las coordenadas Kinect al rango 0-1
                var normalizedX = (armPosition.X - kinectMinX) / (kinectMaxX - kinectMinX);
                var normalizedY = (armPosition.Y - kinectMinY) / (kinectMaxY - kinectMinY);
                
                // Asegurar que estén en el rango 0-1
                normalizedX = Math.Max(0.0f, Math.Min(1.0f, normalizedX));
                normalizedY = Math.Max(0.0f, Math.Min(1.0f, normalizedY));
                
                // Mapear coordenadas Kinect a pantalla con CORRECCIÓN para movimiento horizontal
                var sensitivity = 6.0f; // Multiplicador de sensibilidad ULTRA EXTREMA
                var smoothing = 0.8f; // Suavizado alto para fluidez
                
                // CORRECCIÓN: Mapear X e Y correctamente
                // X: mapear directamente (izquierda a derecha)
                var rawX = (normalizedX - 0.5f) * piecesPanel.Width * sensitivity + (piecesPanel.Width / 2);
                
                // Y: invertir para que arriba sea arriba (arriba a abajo)
                var rawY = (0.5f - normalizedY) * piecesPanel.Height * sensitivity + (piecesPanel.Height / 2);
                
                // Aplicar suavizado para movimiento fluido
                if (kinectCursor != Point.Empty)
                {
                    var screenX = (int)(kinectCursor.X * (1 - smoothing) + rawX * smoothing);
                    var screenY = (int)(kinectCursor.Y * (1 - smoothing) + rawY * smoothing);
                    kinectCursor = new Point(screenX, screenY);
                }
                else
                {
                    kinectCursor = new Point((int)rawX, (int)rawY);
                }
                
                // Asegurar que las coordenadas estén dentro de los límites
                kinectCursor = new Point(
                    Math.Max(0, Math.Min(kinectCursor.X, piecesPanel.Width - 1)),
                    Math.Max(0, Math.Min(kinectCursor.Y, piecesPanel.Height - 1))
                );
                
                // Debug: mostrar coordenadas solo ocasionalmente para evitar trabos
                if (DateTime.Now.Millisecond % 500 < 50) // Solo cada 500ms
                {
                    Console.WriteLine("Brazo detectado - Kinect X:" + armPosition.X.ToString("F2") + " Y:" + armPosition.Y.ToString("F2") + " -> Pantalla X:" + kinectCursor.X + " Y:" + kinectCursor.Y);
                }
                
                
                // Detectar gesto usando distancia mano-muñeca si están disponibles
                if (rightHand.TrackingState == JointTrackingState.Tracked && 
                    rightWrist.TrackingState == JointTrackingState.Tracked)
                {
                    var handDistance = Math.Sqrt(
                        Math.Pow(rightHand.Position.X - rightWrist.Position.X, 2) +
                        Math.Pow(rightHand.Position.Y - rightWrist.Position.Y, 2) +
                        Math.Pow(rightHand.Position.Z - rightWrist.Position.Z, 2));
                    
                    isHandOverPiece = handDistance < 0.15; // MUY sensible para mano abajo
                }
                else
                {
                    // Si no podemos detectar gesto de mano, usar posición Z (profundidad)
                    isHandOverPiece = armPosition.Z > 0.2f; // Mano extendida hacia adelante (más sensible)
                }
                
                // Manejar agarre/suelta de piezas
                if (isHandOverPiece && !isPieceGrabbed)
                {
                    GrabPieceUnderHand();
                }
                else if (isPieceGrabbed)
                {
                    // Verificar si la pieza está en la posición correcta
                    if (selectedPiece != null)
                    {
                        var correctPosition = GetCorrectPosition(selectedPiece);
                        var currentPos = selectedPiece.PictureBox.Location;
                        
                        var distance = Math.Sqrt(Math.Pow(currentPos.X - correctPosition.X, 2) + Math.Pow(currentPos.Y - correctPosition.Y, 2));
                        
                        // Si está cerca de la posición correcta, soltar automáticamente
                        if (distance <= 100) // Tolerancia de 100px
                        {
                            ReleasePiece();
                        }
                        else if (!isHandOverPiece)
                        {
                            // Si no está en posición correcta y no hay mano, mantener agarrada
                            // No hacer nada, mantener la pieza agarrada
                        }
                    }
                }
            }
            else
            {
                // Si no se puede trackear el brazo, ocultar cursor
                kinectCursor = Point.Empty;
                Console.WriteLine("No se detecta brazo");
            }
        }

        private void GrabPieceUnderHand()
        {
            try
            {
                var pieceUnderHand = puzzlePieces.FirstOrDefault(p => 
                    !p.IsPlaced && 
                    kinectCursor.X >= p.PictureBox.Location.X &&
                    kinectCursor.X <= p.PictureBox.Location.X + p.PictureBox.Width &&
                    kinectCursor.Y >= p.PictureBox.Location.Y &&
                    kinectCursor.Y <= p.PictureBox.Location.Y + p.PictureBox.Height);
                
                if (pieceUnderHand != null)
                {
                    selectedPiece = pieceUnderHand;
                    isPieceGrabbed = true;
                    pieceUnderHand.PictureBox.BringToFront();
                }
            }
            catch
            {
                // Ignore errors
            }
        }

        private void ReleasePiece()
        {
            if (selectedPiece != null && isPieceGrabbed)
            {
                var correctPosition = GetCorrectPosition(selectedPiece);
                var currentPos = selectedPiece.PictureBox.Location;
                
                var distance = Math.Sqrt(Math.Pow(currentPos.X - correctPosition.X, 2) + Math.Pow(currentPos.Y - correctPosition.Y, 2));
                
                if (distance <= 100) // Tolerancia de 100px para pegado automático
                {
                    // Snap to exact position
                    selectedPiece.PictureBox.Location = correctPosition;
                    selectedPiece.IsPlaced = true;
                    correctPieces++;
                    
                    // Visual feedback - piece stays green when placed
                    selectedPiece.PictureBox.BackColor = Color.FromArgb(46, 204, 113);
                    selectedPiece.PictureBox.BorderStyle = BorderStyle.FixedSingle;
                    
                    // Hacer la pieza no seleccionable una vez colocada
                    selectedPiece.PictureBox.Enabled = false;
                    
                    // Remover eventos de mouse para que no se pueda mover
                    selectedPiece.PictureBox.MouseDown -= Piece_MouseDown;
                    selectedPiece.PictureBox.MouseMove -= Piece_MouseMove;
                    selectedPiece.PictureBox.MouseUp -= Piece_MouseUp;
                    
                    // Update progress label
                    if (progressLabel != null)
                    {
                        progressLabel.Text = "🧩 " + correctPieces + "/" + (gridRows * gridCols);
                    }
                    
                    Console.WriteLine("¡Pieza pegada correctamente!");
                    
                    // Check win condition
                    if (correctPieces == puzzlePieces.Count)
                    {
                        gameTimer.Stop();
                        MessageBox.Show("🎉 ¡FELICIDADES! ¡Rompecabezas completado!");
                        ShowModeSelection();
                    }
                }
                else
                {
                    // Piece not in correct position, keep it where it is
                    Console.WriteLine("Pieza no en posición correcta, manteniendo posición actual");
                }
                
                selectedPiece = null;
                isPieceGrabbed = false;
            }
        }

        private void KinectTimer_Tick(object sender, EventArgs e)
        {
            // Actualización fluida con máximo rendimiento (no importa usar más RAM)
            if (kinectCursor != Point.Empty && piecesPanel != null)
            {
                if (isPieceGrabbed && selectedPiece != null && selectedPiece.PictureBox != null)
                {
                    var newLocation = new Point(
                        kinectCursor.X - selectedPiece.PictureBox.Width / 2,
                        kinectCursor.Y - selectedPiece.PictureBox.Height / 2
                    );
                    
                    var maxX = piecesPanel.Width - selectedPiece.PictureBox.Width;
                    var maxY = piecesPanel.Height - selectedPiece.PictureBox.Height;
                    
                    newLocation.X = Math.Max(0, Math.Min(maxX, newLocation.X));
                    newLocation.Y = Math.Max(0, Math.Min(maxY, newLocation.Y));
                    
                    // Actualizar siempre para máximo fluidez (no importa usar más recursos)
                    selectedPiece.PictureBox.Location = newLocation;
                    selectedPiece.PictureBox.BringToFront();
                }
                
                // Invalidar área más grande para movimiento más fluido
                try
                {
                    var cursorRect = new Rectangle(kinectCursor.X - 30, kinectCursor.Y - 30, 60, 60);
                    piecesPanel.Invalidate(cursorRect);
                }
                catch
                {
                    // Si falla, invalidar todo el panel para máxima fluidez
                    piecesPanel.Invalidate();
                }
            }
        }

        protected override void OnFormClosed(FormClosedEventArgs e)
        {
            if (kinectSensor != null)
            {
                kinectSensor.Stop();
                kinectSensor = null;
            }
            
            if (kinectTimer != null)
            {
                kinectTimer.Stop();
                kinectTimer = null;
            }
            
            if (gameTimer != null)
            {
                gameTimer.Stop();
                gameTimer = null;
            }
            
            base.OnFormClosed(e);
        }
    }

    public class PuzzlePiece
    {
        public Image Image { get; set; }
        public int OriginalRow { get; set; }
        public int OriginalCol { get; set; }
        public int Width { get; set; }
        public int Height { get; set; }
        public PictureBox PictureBox { get; set; }
        public bool IsPlaced { get; set; }
    }

    static class Program
    {
        [STAThread]
        static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new PuzzleModern());
        }
    }
}
