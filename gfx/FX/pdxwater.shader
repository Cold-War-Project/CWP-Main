Includes = {
	"cw/terrain.fxh"
	"cw/shadow.fxh"
	"jomini/jomini_water_pdxmesh.fxh"
	"jomini/jomini_mapobject.fxh"
	"sharedconstants.fxh"
	"distance_fog.fxh"
	"coloroverlay.fxh"
	"coloroverlay_naval_mission.fxh"
	"fog_of_war.fxh"
	"ssao_struct.fxh"
	"pdxwater_game.fxh"
	"lowspec_water.fxh"
}

RasterizerState RasterizerStateBorderLerp
{
	DepthBias = -200
	SlopeScaleDepthBias = -1
}

DepthStencilState DepthStencilStateBorderLerp
{
	DepthWriteEnable = no
}

PixelShader =
{
	TextureSampler FlatmapTexture
	{
		Ref = Flatmap
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Clamp"
	}
	TextureSampler ShadowMap
	{
		Ref = PdxShadowmap
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Clamp"
		SampleModeV = "Clamp"
		CompareFunction = less_equal
		SamplerType = "Compare"
	}

	Code
	[[
		SWaterParameters SetWaterParameters( VS_OUTPUT_WATER Input )
		{
			float2 HeightmapCoordinate = Input.WorldSpacePos.xz;
			#ifdef JOMINIWATER_BORDER_LERP
				HeightmapCoordinate.x -= JOMINIWATER_MapSize.x;
			#endif
			float Height = GetHeightMultisample( HeightmapCoordinate, 0.65 );
			float Depth = Input.WorldSpacePos.y - Height;

			SWaterParameters Params;
			Params._ScreenSpacePos = Input.Position;
			Params._WorldSpacePos = Input.WorldSpacePos;
			Params._WorldUV = Input.UV01;
			Params._Depth = Depth;
			Params._NoiseScale = 0.05f;
			Params._WaveSpeedScale = 1.0f;
			Params._WaveNoiseFlattenMult = 1.0f;

			#if !defined( WATER_UI )
				Params._FlowNormal = CalcFlowGame( FlowMapTexture, FlowNormalTexture, Params._WorldUV, Params._WorldSpacePos.xz, Params._FlowFoamMask );
			#else
				SWaterMeshShaderData UserData;
				UserData = GetWaterMeshShaderData( Input.InstanceIndex );
				Params._FlowNormal = CalcUiFlowGame( FlowNormalTexture, FlowNormalTexture, Params._FlowFoamMask, Params._WorldSpacePos, UserData._ShipSpeed );
			#endif


			return Params;
		}

		// CWP: the switch of the war room theme. Its flat map (gfx/map/textures/cwp_board.dds)
		// is wider for its height than all others (8192 x 3520, theirs 8192 x 3616 or 3624). Asking for the
		// size reads no texture, and all other themes skip every branch marked CWP.
		bool CwpWarRoom()
		{
			float2 Size;
			PdxTex2DSize( FlatmapTexture, Size );
			return Size.x > 2.3f * Size.y;
		}
	]]

	MainCode GameWaterPixelShader
	{
		Input = "VS_OUTPUT_WATER"
		Output = "PS_COLOR_SSAO"
		Code
		[[
			PDX_MAIN
			{
				PS_COLOR_SSAO Out;
				float4 Water = float4( 0.0f, 0.0f, 1.0f, 1.0f );

				#if defined( LOW_QUALITY_SHADERS )
					Water = CalcWaterLowSpec( Input );
				#else
					SWaterParameters Params = SetWaterParameters( Input );
					#if defined( POND )
						Water = GameCalcWaterPond( Params );
					#elif defined( WATER_UI )
						Water = GameCalcWaterUi( Params, Input.InstanceIndex );
					#else
						Water = GameCalcWater( Params );
					#endif
				#endif

				#ifdef CANAL
					Water.a = 1.0f;
				#endif
				clip( Water.a - 0.001f );
				float2 ProvinceCoords = Input.WorldSpacePos.xz / _ProvinceMapSize;

				// Simple shadows
				#ifndef LOW_QUALITY_SHADERS
					float4 ShadowProj = mul( ShadowMapTextureMatrix, float4( Input.WorldSpacePos, 1.0 ) );
					float ShadowTerm = CalculateShadow( ShadowProj, ShadowMap );
					Water.rgb = Water.rgb * saturate( ShadowTerm + _WaterShadowMultiplier );
				#endif

				// CWP: the near black sea of the mod's old map
				#if !defined( POND ) && !defined( GUI_SHADER ) && !defined( WATER_UI )
					bool WarRoom = CwpWarRoom();
					if ( WarRoom ) { Water.rgb *= float3( 0.42f, 0.30f, 0.42f ); }
				#endif

				// Fog
				Water.rgb = ApplyFogOfWar( Water.rgb, Input.WorldSpacePos, 0.4 );
				#if !defined( POND ) && !defined( GUI_SHADER ) && !defined( WATER_UI )
					float3 Clear = Water.rgb; // CWP
				#endif
				Water.rgb = GameApplyDistanceFog( Water.rgb, Input.WorldSpacePos );
				#if !defined( POND ) && !defined( GUI_SHADER ) && !defined( WATER_UI )
					// CWP: distance darkens, as in CwpHaze() of pdxterrain.shader
					if ( WarRoom ) { Water.rgb = lerp( Water.rgb, Clear * lerp( vec3( 1.0f ), float3( 0.70f, 0.74f, 0.86f ), GameCalculateDistanceFogFactor( Input.WorldSpacePos ) ), saturate( ( CameraPosition.y - 200.0f ) / 400.0f ) ); }
				#endif

				// Flatmap texture and style
				#if !defined ( POND ) && !defined( GUI_SHADER )
					if( _FlatmapLerp > 0.0f )
					{
						float3 Flatmap = PdxTex2D( FlatmapTexture, Input.UV01 ).rgb;
						#ifndef WATER_UI // CWP
						if ( WarRoom ) { Flatmap += vec3( 0.0068f ); } else // CWP: as in CwpBoard() of pdxterrain.shader
						#endif // CWP
						Flatmap = ApplyDynamicFlatmap( Flatmap, ProvinceCoords, Input.WorldSpacePos.xz );
						Water.rgb = lerp( Water.rgb, Flatmap, _FlatmapLerp );
					}
				#endif

				// Naval mission overlay, weighted so it hands over to the terrain pass on the flatmap
				#if !defined( POND ) && !defined( GUI_SHADER )
					if ( _EnableMapNavalMission == true )
					{
						ApplyNavalMissionOverlay( Water.rgb, ProvinceCoords, Input.WorldSpacePos.xz * _WorldSpaceToTerrain0To1, 1.0 - _FlatmapLerp );
					}
				#endif

				// Output
				Out.Color = Water;

				// Process to mask out SSAO where water become opaque, using SSAO color
				Out.SSAOColor = float4( 1.0f, 1.0f, 1.0f, Water.a );

				return Out;
			}
		]]
	}
}

RasterizerState RasterizerState
{
	DepthBias = 0
	SlopeScaleDepthBias = 0
}

BlendState UiWaterBlendState
{
	BlendEnable = yes
	SourceBlend = "src_alpha"
	DestBlend = "inv_src_alpha"
	WriteMask = "RED|GREEN|BLUE|ALPHA"
}


Effect water
{
	VertexShader = "JominiWaterVertexShader"
	PixelShader = "GameWaterPixelShader"
}

Effect water_border_lerp
{
	VertexShader = "JominiWaterVertexShader"
	PixelShader = "GameWaterPixelShader"

	RasterizerState = "RasterizerStateBorderLerp"
	DepthStencilState = "DepthStencilStateBorderLerp"

	Defines = { "JOMINIWATER_BORDER_LERP" }
}

Effect water_pond
{
	VertexShader = "VS_jomini_water_mesh"
	PixelShader = "GameWaterPixelShader"

	Defines = { "POND" }
}
Effect water_pond_mapobject
{
	VertexShader = "VS_jomini_water_mapobject"
	PixelShader = "GameWaterPixelShader"
}

Effect lake
{
	VertexShader = "VS_jomini_water_mesh"
	PixelShader = "GameWaterPixelShader"

	Defines = { "LAKE" }
}
Effect lake_mapobject
{
	VertexShader = "VS_jomini_water_mapobject"
	PixelShader = "GameWaterPixelShader"

	Defines = { "LAKE" }
}


Effect water_canal
{
	VertexShader = "VS_jomini_water_mesh"
	PixelShader = "GameWaterPixelShader"

	Defines = { "PDX_MESH_SNAP_VERTICES_TO_TERRAIN" "CANAL" }
}
Effect water_canal_mapobject
{
	VertexShader = "VS_jomini_water_mapobject"
	PixelShader = "GameWaterPixelShader"

	Defines = { "PDX_MESH_SNAP_VERTICES_TO_TERRAIN" "CANAL" }
}

Effect water_ui
{
	VertexShader = "VS_jomini_water_mesh"
	PixelShader = "GameWaterPixelShader"

	BlendState = "UiWaterBlendState"

	Defines = { "WATER_UI" }
}